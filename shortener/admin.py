from django.contrib import admin
from .models import ShortURL


@admin.register(ShortURL)
class ShortURLAdmin(admin.ModelAdmin):
    list_display = ['short_key', 'original_url', 'user', 'click_count', 'created_at']
    list_filter = ['created_at', 'user']
    search_fields = ['short_key', 'original_url', 'user__username']
    readonly_fields = ['click_count', 'created_at', 'updated_at']
