from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import CustomUser


class CustomUserAdmin(BaseUserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'total_points', 'current_streak', 'is_staff']
    list_filter = ['is_staff', 'is_superuser', 'is_active', 'date_joined']
    search_fields = ['username', 'first_name', 'last_name', 'email']
    ordering = ['-date_joined']

    fieldsets = BaseUserAdmin.fieldsets + (
        ('Statistika', {
            'fields': ('total_points', 'current_streak', 'longest_streak', 'last_activity_date'),
        }),
    )

    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Qo\'shimcha', {
            'fields': ('total_points', 'current_streak'),
        }),
    )


# Admin panelga ro'yxatdan o'tkazish
admin.site.register(CustomUser, CustomUserAdmin)

