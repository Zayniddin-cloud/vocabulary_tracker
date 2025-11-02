from django.db import models
from django.utils import timezone
from django.conf import settings

# Create your models here.

class TestSession(models.Model):
    """
    Test sessiyasi
    """
    TEST_TYPE_CHOICES = [
        ('en_to_uz', 'Inglizcha → O\'zbekcha'),
        ('uz_to_en', 'O\'zbekcha → Inglizcha'),
        ('mixed', 'Aralash'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='test_sessions',
        verbose_name="Foydalanuvchi"
    )

    date = models.DateTimeField(
        default=timezone.now,
        verbose_name="Test sanasi"
    )

    total_questions = models.IntegerField(
        verbose_name="Jami savollar"
    )

    correct_answers = models.IntegerField(
        default=0,
        verbose_name="To'g'ri javoblar"
    )

    test_type = models.CharField(
        max_length=20,
        choices=TEST_TYPE_CHOICES,
        default='mixed',
        verbose_name="Test turi"
    )

    score_percentage = models.FloatField(
        default=0,
        verbose_name="Ball (foizda)"
    )

    is_completed = models.BooleanField(
        default=False,
        verbose_name="Yakunlanganmi?"
    )

    points_earned = models.IntegerField(
        default=0,
        verbose_name="Olingan ballar"
    )

    class Meta:
        verbose_name = "Test sessiyasi"
        verbose_name_plural = "Test sessiyalari"
        ordering = ['-date']

    def __str__(self):
        return f"{self.user.username} - {self.date.strftime('%Y-%m-%d')} - {self.score_percentage}%"

    def calculate_score(self):
        """
        Ballni hisoblash
        """
        if self.total_questions > 0:
            self.score_percentage = (self.correct_answers / self.total_questions) * 100

            # Ball berish
            if self.score_percentage == 100:
                self.points_earned = 50
            elif self.score_percentage >= 90:
                self.points_earned = 30
            elif self.score_percentage >= 70:
                self.points_earned = 15
            else:
                self.points_earned = 5

            self.save()


class TestQuestion(models.Model):
    """
    Test savoli
    """
    QUESTION_TYPE_CHOICES = [
        ('en_to_uz', 'Inglizcha → O\'zbekcha'),
        ('uz_to_en', 'O\'zbekcha → Inglizcha'),
    ]

    test_session = models.ForeignKey(
        TestSession,
        on_delete=models.CASCADE,
        related_name='questions',
        verbose_name="Test sessiyasi"
    )

    vocabulary = models.ForeignKey(
        'vocabulary.Vocabulary',
        on_delete=models.CASCADE,
        verbose_name="So'z"
    )

    question_text = models.CharField(
        max_length=200,
        verbose_name="Savol matni"
    )

    correct_answer = models.CharField(
        max_length=200,
        verbose_name="To'g'ri javob"
    )

    user_answer = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Foydalanuvchi javobi"
    )

    is_correct = models.BooleanField(
        default=False,
        verbose_name="To'g'ri javob berilganmi?"
    )

    question_type = models.CharField(
        max_length=20,
        choices=QUESTION_TYPE_CHOICES,
        verbose_name="Savol turi"
    )

    class Meta:
        verbose_name = "Test savoli"
        verbose_name_plural = "Test savollari"

    def __str__(self):
        return f"{self.question_text} → {self.correct_answer}"

    def check_answer(self, user_answer):
        """
        Javobni tekshirish
        """
        self.user_answer = user_answer.strip().lower()
        self.is_correct = self.user_answer == self.correct_answer.strip().lower()
        self.save()

        # Vocabulary mastery yangilash
        self.vocabulary.update_mastery(self.is_correct)

        return self.is_correct