from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .services import TestService
from .models import TestSession


@login_required(login_url='login')
def test_check_view(request):
    """
    Test borligini tekshirish (dashboard'dan chaqiriladi)
    """
    service = TestService(request.user)

    # Faol test bormi?
    active_test = service.get_active_test()
    if active_test:
        return redirect('take_test', test_id=active_test.id)

    # Yangi test kerakmi?
    if service.should_take_test():
        test_session = service.create_test_session()
        if test_session:
            messages.info(request, "📝 Bugun uchun testingiz tayyor!")
            return redirect('take_test', test_id=test_session.id)
        else:
            messages.warning(request, "Test yaratishda xatolik. Kamida 5 ta so'z qo'shing.")

    # Test kerak emas
    return redirect('dashboard')


@login_required(login_url='login')
def take_test_view(request, test_id):
    """
    Test topshirish sahifasi
    """
    test_session = get_object_or_404(
        TestSession,
        id=test_id,
        user=request.user,
        is_completed=False
    )

    questions = test_session.questions.all()

    if request.method == 'POST':
        # Javoblarni yig'ish
        answers = {}
        for question in questions:
            answer = request.POST.get(f'question_{question.id}', '')
            answers[str(question.id)] = answer

        # Testni tekshirish
        service = TestService(request.user)
        service.submit_test(test_session, answers)

        messages.success(
            request,
            f"✅ Test yakunlandi! Ball: {test_session.score_percentage:.1f}% "
            f"(+{test_session.points_earned} ball)"
        )

        return redirect('test_result', test_id=test_session.id)

    context = {
        'test_session': test_session,
        'questions': questions,
    }

    return render(request, 'testing/test_session.html', context)


@login_required(login_url='login')
def test_result_view(request, test_id):
    """
    Test natijasini ko'rsatish
    """
    test_session = get_object_or_404(
        TestSession,
        id=test_id,
        user=request.user,
        is_completed=True
    )

    questions = test_session.questions.all()

    context = {
        'test_session': test_session,
        'questions': questions,
    }

    return render(request, 'testing/test_result.html', context)