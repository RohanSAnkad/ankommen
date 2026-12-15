from django.contrib import admin

from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "citizenship", "purpose", "arrival_date", "updated_at")
    list_filter = ("citizenship", "purpose")
