from django.contrib import admin

from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "city", "email_alerts", "joined_at")
    list_filter = ("email_alerts", "city")
    search_fields = ("user__username", "user__email", "phone", "city")
