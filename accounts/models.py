from django.contrib.auth.models import AbstractUser
from django.db import models

# Create your models here.

class CustomUser(AbstractUser):

    total_points = models.IntegerField(
        default=0,
        verbose_name='Umumiy Ballar',
    )

    current_streak = models.IntegerField(
        default=0,
        verbose_name='Hozirgi ketma-ketlik',
    )

    longest_streak = models.IntegerField(
        default=0,
        verbose_name='Eng uzun ketma-ketlik',
    )

class Meta:
    verbose_name = 'Foydalanuvchi'
    verbose_name_plural = 'Foydalanuvchilar'
    def __str__(self):
        return self.username
