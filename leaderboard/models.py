from django.db import models
from django.conf import settings


class LeaderboardEntry(models.Model):
    """
    Reyting jadvali yozuvi
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='leaderboard_entries',
        verbose_name="Foydalanuvchi"
    )

    year = models.IntegerField(
        verbose_name="Yil"
    )

    month = models.IntegerField(
        verbose_name="Oy"
    )

    total_words = models.IntegerField(
        default=0,
        verbose_name="Jami so'zlar"
    )

    average_test_score = models.FloatField(
        default=0,
        verbose_name="O'rtacha test balli"
    )

    total_points = models.IntegerField(
        default=0,
        verbose_name="Jami ballar"
    )

    rank = models.IntegerField(
        default=0,
        verbose_name="O'rni"
    )

    last_updated = models.DateTimeField(
        auto_now=True,
        verbose_name="Oxirgi yangilanish"
    )

    class Meta:
        verbose_name = "Reyting yozuvi"
        verbose_name_plural = "Reyting yozuvlari"
        unique_together = ['user', 'year', 'month']
        ordering = ['rank']
        indexes = [
            models.Index(fields=['year', 'month', 'rank']),
        ]

    def __str__(self):
        return f"#{self.rank} - {self.user.username} ({self.total_points} ball)"


