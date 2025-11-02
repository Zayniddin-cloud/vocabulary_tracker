from django.contrib import admin
from .models import Vocabulary, DailyProgress


@admin.register(Vocabulary)
class VocabularyAdmin(admin.ModelAdmin):
    list_display = ['english_word', 'uzbek_translation', 'user', 'mastery_level', 'date_added']
    list_filter = ['user', 'date_added', 'mastery_level']
    search_fields = ['english_word', 'uzbek_translation', 'user__username']
    ordering = ['-date_added']


@admin.register(DailyProgress)
class DailyProgressAdmin(admin.ModelAdmin):
    list_display = ['user', 'date', 'words_added_count', 'test_score', 'points_earned']
    list_filter = ['user', 'date', 'has_completed_test']
    ordering = ['-date']