from django.db.models import Sum, Avg, Count, Q  # <-- Q ni qo'shing
from django.utils import timezone
from vocabulary.models import DailyProgress
from .models import LeaderboardEntry
from accounts.models import CustomUser


class LeaderboardService:
    """
    Reyting tizimi xizmati
    """

    def __init__(self, year=None, month=None):
        today = timezone.now()
        self.year = year or today.year
        self.month = month or today.month

    def update_leaderboard(self):
        """
        Reytingni yangilash (barcha foydalanuvchilar uchun)
        """
        users = CustomUser.objects.all()

        leaderboard_data = []

        for user in users:
            # Foydalanuvchining shu oydagi statistikasi
            stats = DailyProgress.objects.filter(
                user=user,
                date__year=self.year,
                date__month=self.month
            ).aggregate(
                total_words=Sum('words_added_count'),
                total_tests=Count('id', filter=Q(has_completed_test=True)),
                avg_score=Avg('test_score', filter=Q(has_completed_test=True))
            )

            total_words = stats['total_words'] or 0
            avg_score = stats['avg_score'] or 0

            # Ball hisoblash
            total_points = (total_words * 1) + (avg_score * 10)

            # Bonus: 100% test natijasi uchun
            perfect_tests = DailyProgress.objects.filter(
                user=user,
                date__year=self.year,
                date__month=self.month,
                test_score=100
            ).count()
            total_points += (perfect_tests * 50)

            leaderboard_data.append({
                'user': user,
                'total_words': total_words,
                'avg_score': avg_score,
                'total_points': int(total_points)
            })

        # Ball bo'yicha saralash
        leaderboard_data.sort(key=lambda x: x['total_points'], reverse=True)

        # O'rinlarni belgilash va saqlash
        for rank, data in enumerate(leaderboard_data, start=1):
            LeaderboardEntry.objects.update_or_create(
                user=data['user'],
                year=self.year,
                month=self.month,
                defaults={
                    'total_words': data['total_words'],
                    'average_test_score': data['avg_score'],
                    'total_points': data['total_points'],
                    'rank': rank
                }
            )

        return len(leaderboard_data)

    def get_leaderboard(self, limit=50):
        """
        Reytingni olish
        """
        return LeaderboardEntry.objects.filter(
            year=self.year,
            month=self.month
        ).select_related('user').order_by('rank')[:limit]

    def get_user_rank(self, user):
        """
        Foydalanuvchining o'rnini olish
        """
        try:
            entry = LeaderboardEntry.objects.get(
                user=user,
                year=self.year,
                month=self.month
            )
            return entry
        except LeaderboardEntry.DoesNotExist:
            return None