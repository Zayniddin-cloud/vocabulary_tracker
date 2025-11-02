from django.contrib import admin
from .models import TestSession, TestQuestion


@admin.register(TestSession)
class TestSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'date', 'total_questions', 'correct_answers', 'score_percentage', 'is_completed']
    list_filter = ['is_completed', 'date', 'test_type']
    search_fields = ['user__username']
    ordering = ['-date']


@admin.register(TestQuestion)
class TestQuestionAdmin(admin.ModelAdmin):
    list_display = ['test_session', 'question_text', 'correct_answer', 'user_answer', 'is_correct']
    list_filter = ['is_correct', 'question_type']