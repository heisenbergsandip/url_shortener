from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class ShortURL(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='short_urls')
    original_url = models.URLField(max_length=2048)
    short_key = models.CharField(max_length=10, unique=True, db_index=True)
    custom_alias = models.CharField(max_length=50, blank=True, null=True)
    click_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['short_key']),
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        return f"{self.short_key} -> {self.original_url}"

    def is_expired(self):
        if self.expires_at:
            return timezone.now() > self.expires_at
        return False

    def increment_clicks(self):
        self.click_count = models.F('click_count') + 1
        self.save(update_fields=['click_count'])
        self.refresh_from_db()
