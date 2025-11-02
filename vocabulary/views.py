from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .forms import BulkVocabularyForm
from .models import Vocabulary, DailyProgress


@login_required(login_url='login')
def add_words_view(request):
    """
    So'z qo'shish sahifasi
    """
    # YANGI: Test tekshiruvi
    from testing.services import TestService

    service = TestService(request.user)

    # Faol test bormi?
    active_test = service.get_active_test()
    if active_test:
        messages.warning(request, "❌ Avval testni tugating!")
        return redirect('take_test', test_id=active_test.id)

    # Test topshirish kerakmi?
    if service.should_take_test():
        messages.warning(request, "❌ Avval bugungi testni topshiring!")
        return redirect('test_check')

    today = timezone.now().date()

    # Bugungi progress olish yoki yaratish
    daily_progress, created = DailyProgress.objects.get_or_create(
        user=request.user,
        date=today,
        defaults={
            'words_added_count': 0,
            'words_tested_count': 0,
            'test_score': 0,
            'points_earned': 0,
            'has_completed_test': False
        }
    )

    # MUHIM: Agar bugun test topshirilmagan bo'lsa, so'z qo'shishga ruxsat bermaslik
    # (Bu funksiyani keyingi bosqichda qo'shamiz, hozircha oddiy versiya)

    if request.method == 'POST':
        form = BulkVocabularyForm(request.POST)
        if form.is_valid():
            words_data = form.cleaned_data['words_text']

            added_count = 0
            duplicate_count = 0

            for word_data in words_data:
                english = word_data['english']
                uzbek = word_data['uzbek']

                # Dublikatni tekshirish
                existing = Vocabulary.objects.filter(
                    user=request.user,
                    english_word__iexact=english
                ).first()

                if existing:
                    duplicate_count += 1
                    continue

                # Yangi so'z qo'shish
                Vocabulary.objects.create(
                    user=request.user,
                    english_word=english,
                    uzbek_translation=uzbek,
                    mastery_level=0
                )
                added_count += 1

            # Daily progress yangilash
            daily_progress.words_added_count += added_count
            daily_progress.save()

            # Foydalanuvchi umumiy ball qo'shish
            request.user.total_points += added_count  # Har bir so'z uchun 1 ball
            request.user.last_activity_date = today
            request.user.save()

            # Xabar ko'rsatish
            if added_count > 0:
                messages.success(
                    request,
                    f"✅ {added_count} ta so'z muvaffaqiyatli qo'shildi! "
                    f"(+{added_count} ball)"
                )

            if duplicate_count > 0:
                messages.warning(
                    request,
                    f"⚠️ {duplicate_count} ta so'z allaqachon mavjud (o'tkazib yuborildi)"
                )

            return redirect('word_list')
        else:
            messages.error(request, "Xatolik yuz berdi. Iltimos, formatni tekshiring.")
    else:
        form = BulkVocabularyForm()

    context = {
        'form': form,
        'daily_progress': daily_progress,
        'total_words': Vocabulary.objects.filter(user=request.user).count()
    }

    return render(request, 'vocabulary/add_words.html', context)


@login_required(login_url='login')
def word_list_view(request):
    """
    Foydalanuvchining barcha so'zlari
    """
    words = Vocabulary.objects.filter(user=request.user).order_by('-date_added')

    # Statistika
    total_words = words.count()
    mastered_words = words.filter(mastery_level__gte=80).count()
    learning_words = words.filter(mastery_level__lt=80, mastery_level__gt=0).count()
    new_words = words.filter(mastery_level=0).count()

    context = {
        'words': words,
        'total_words': total_words,
        'mastered_words': mastered_words,
        'learning_words': learning_words,
        'new_words': new_words,
    }

    return render(request, 'vocabulary/word_list.html', context)


@login_required(login_url='login')
def delete_word_view(request, word_id):
    """
    So'zni o'chirish
    """
    try:
        word = Vocabulary.objects.get(id=word_id, user=request.user)
        word.delete()
        messages.success(request, f"'{word.english_word}' so'zi o'chirildi.")
    except Vocabulary.DoesNotExist:
        messages.error(request, "So'z topilmadi.")

    return redirect('word_list')