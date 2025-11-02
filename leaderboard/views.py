from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import datetime, timedelta
from .services import LeaderboardService


@login_required(login_url='login')
def leaderboard_view(request):
    """
    Reyting sahifasi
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

    # Reyting service
    service = LeaderboardService(year, month)

    # Reytingni yangilash (har safar sahifa ochilganda)
    service.update_leaderboard()

    # Top 50 ni olish
    leaderboard = service.get_leaderboard(limit=50)

    # Foydalanuvchining o'rni
    user_rank = service.get_user_rank(request.user)

    # Oy navigation
    current_date = datetime(year, month, 1)
    prev_month = (current_date - timedelta(days=1))
    next_month_date = current_date.replace(day=28) + timedelta(days=4)
    next_month = next_month_date.replace(day=1)

    context = {
        'year': year,
        'month': month,
        'month_name': current_date.strftime('%B'),
        'leaderboard': leaderboard,
        'user_rank': user_rank,
        'prev_month': prev_month,
        'next_month': next_month,
    }

    return render(request, 'leaderboard/leaderboards.html', context)