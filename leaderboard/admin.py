from django.contrib import admin
from .models import LeaderboardEntry


@admin.register(LeaderboardEntry)
class LeaderboardEntryAdmin(admin.ModelAdmin):
    list_display = ['rank', 'user', 'year', 'month', 'total_words', 'average_test_score', 'total_points']
    list_filter = ['year', 'month']
    search_fields = ['user__username']
    ordering = ['rank']