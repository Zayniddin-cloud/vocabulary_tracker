from django.db import models
from django.conf import settings
from django.utils import timezone


class Vocabulary(models.Model):
    """
    Foydalanuvchining so'zlari
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='vocabularies',
        verbose_name="Foydalanuvchi"
    )

    english_word = models.CharField(
        max_length=200,
        verbose_name="Inglizcha so'z"
    )

    uzbek_translation = models.CharField(
        max_length=200,
        verbose_name="O'zbekcha tarjima"
    )

    date_added = models.DateTimeField(
        default=timezone.now,
        verbose_name="Qo'shilgan sana"
    )

    mastery_level = models.IntegerField(
        default=0,
        verbose_name="O'zlashtirish darajasi (0-100)"
    )

    times_correct = models.IntegerField(
        default=0,
        verbose_name="To'g'ri javoblar soni"
    )

    times_tested = models.IntegerField(
        default=0,
        verbose_name="Jami test qilingan"
    )

    last_tested = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Oxirgi test sanasi"
    )

    class Meta:
        verbose_name = "So'z"
        verbose_name_plural = "So'zlar"
        ordering = ['-date_added']
        indexes = [
            models.Index(fields=['user', 'date_added']),
        ]

    def __str__(self):
        return f"{self.english_word} - {self.uzbek_translation}"

    def update_mastery(self, is_correct):
        """
        O'zlashtirish darajasini yangilash
        """
        self.times_tested += 1

        if is_correct:
            self.times_correct += 1
            # To'g'ri javob - mastery oshadi (+10%)
            self.mastery_level = min(100, self.mastery_level + 10)
        else:
            # Noto'g'ri javob - mastery kamayadi (-5%)
            self.mastery_level = max(0, self.mastery_level - 5)

        self.last_tested = timezone.now()
        self.save()


class DailyProgress(models.Model):
    """
    Kunlik o'sish statistikasi
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='daily_progress',
        verbose_name="Foydalanuvchi"
    )

    date = models.DateField(
        verbose_name="Sana"
    )

    words_added_count = models.IntegerField(
        default=0,
        verbose_name="Qo'shilgan so'zlar soni"
    )

    words_tested_count = models.IntegerField(
        default=0,
        verbose_name="Test qilingan so'zlar"
    )

    test_score = models.FloatField(
        default=0,
        verbose_name="Test balli (0-100)"
    )

    points_earned = models.IntegerField(
        default=0,
        verbose_name="Olingan ballar"
    )

    has_completed_test = models.BooleanField(
        default=False,
        verbose_name="Test topshirilganmi?"
    )

    class Meta:
        verbose_name = "Kunlik o'sish"
        verbose_name_plural = "Kunlik o'sishlar"
        unique_together = ['user', 'date']
        ordering = ['-date']
        indexes = [
            models.Index(fields=['user', 'date']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.date}"