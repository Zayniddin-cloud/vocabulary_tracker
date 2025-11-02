from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Avg, Count, Max
from django.utils import timezone
from datetime import datetime, timedelta
from calendar import monthrange
from vocabulary.models import Vocabulary, DailyProgress
from testing.models import TestSession


@login_required(login_url='login')
def statistics_view(request):
    """
    Statistika sahifasi - oylik kalendar va grafiklar
    """
    # URL dan yil va oy olish
    year = request.GET.get('year', timezone.now().year)
    month = request.GET.get('month', timezone.now().month)

    try:
        year = int(year)
        month = int(month)
    except (ValueError, TypeError):
        year = timezone.now().year
        month = timezone.now().month

    # Oy boshi va oxiri
    first_day = datetime(year, month, 1).date()
    last_day_num = monthrange(year, month)[1]
    last_day = datetime(year, month, last_day_num).date()

    # Oylik daily progress
    daily_data = DailyProgress.objects.filter(
        user=request.user,
        date__gte=first_day,
        date__lte=last_day
    ).order_by('date')

    # Kalendar uchun ma'lumotlar
    calendar_data = {}
    for day in daily_data:
        calendar_data[day.date.day] = {
            'words': day.words_added_count,
            'test_score': day.test_score,
            'points': day.points_earned,
            'has_test': day.has_completed_test
        }

    # Oylik statistika
    month_stats = {
        'total_words': daily_data.aggregate(Sum('words_added_count'))['words_added_count__sum'] or 0,
        'total_tests': daily_data.filter(has_completed_test=True).count(),
        'avg_test_score': daily_data.filter(has_completed_test=True).aggregate(Avg('test_score'))[
                              'test_score__avg'] or 0,
        'total_points': daily_data.aggregate(Sum('points_earned'))['points_earned__sum'] or 0,
        'active_days': daily_data.filter(words_added_count__gt=0).count(),
    }

    # Eng faol kun
    most_active = daily_data.order_by('-words_added_count').first()
    if most_active:
        month_stats['most_active_day'] = most_active.date
        month_stats['most_active_words'] = most_active.words_added_count
    else:
        month_stats['most_active_day'] = None
        month_stats['most_active_words'] = 0

    # Grafik uchun ma'lumotlar (JSON format)
    chart_labels = []
    chart_words = []
    chart_scores = []

    for day_num in range(1, last_day_num + 1):
        chart_labels.append(day_num)
        if day_num in calendar_data:
            chart_words.append(calendar_data[day_num]['words'])
            chart_scores.append(calendar_data[day_num]['test_score'])
        else:
            chart_words.append(0)
            chart_scores.append(0)

    # Haftaning kunlari statistikasi
    weekday_stats = {}
    weekday_names = ['Dushanba', 'Seshanba', 'Chorshanba', 'Payshanba', 'Juma', 'Shanba', 'Yakshanba']

    for i in range(7):
        weekday_data = daily_data.filter(date__week_day=(i + 2) % 7 + 1)
        weekday_stats[weekday_names[i]] = {
            'total_words': weekday_data.aggregate(Sum('words_added_count'))['words_added_count__sum'] or 0,
            'count': weekday_data.filter(words_added_count__gt=0).count()
        }

    # Mastery statistikasi
    all_words = Vocabulary.objects.filter(user=request.user)
    mastery_stats = {
        'mastered': all_words.filter(mastery_level__gte=80).count(),
        'learning': all_words.filter(mastery_level__gte=30, mastery_level__lt=80).count(),
        'beginner': all_words.filter(mastery_level__lt=30).count(),
    }

    # Oy navigation uchun
    current_date = datetime(year, month, 1)
    prev_month = (current_date - timedelta(days=1))
    next_month_date = current_date.replace(day=28) + timedelta(days=4)
    next_month = next_month_date.replace(day=1)

    context = {
        'year': year,
        'month': month,
        'month_name': current_date.strftime('%B'),
        'calendar_data': calendar_data,
        'month_stats': month_stats,
        'chart_labels': chart_labels,
        'chart_words': chart_words,
        'chart_scores': chart_scores,
        'weekday_stats': weekday_stats,
        'mastery_stats': mastery_stats,
        'prev_month': prev_month,
        'next_month': next_month,
        'days_in_month': last_day_num,
    }

    return render(request, 'stats/statistics.html', context)