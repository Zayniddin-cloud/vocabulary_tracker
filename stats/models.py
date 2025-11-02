from django.db import models
from django.conf import settings

# Create your models here.

class MonthlyStats(models.Model):
    """
    Oylik statistika
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='monthly_stats',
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

    total_tests = models.IntegerField(
        default=0,
        verbose_name="Jami testlar"
    )

    average_score = models.FloatField(
        default=0,
        verbose_name="O'rtacha ball"
    )

    total_points = models.IntegerField(
        default=0,
        verbose_name="Jami ballar"
    )

    most_active_day = models.DateField(
        null=True,
        blank=True,
        verbose_name="Eng faol kun"
    )

    streak_days = models.IntegerField(
        default=0,
        verbose_name="Ketma-ket kunlar"
    )

    last_updated = models.DateTimeField(
        auto_now=True,
        verbose_name="Oxirgi yangilanish"
    )

    class Meta:
        verbose_name = "Oylik statistika"
        verbose_name_plural = "Oylik statistikalar"
        unique_together = ['user', 'year', 'month']
        ordering = ['-year', '-month']

    def __str__(self):
        return f"{self.user.username} - {self.year}/{self.month}"