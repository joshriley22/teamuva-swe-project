from django.db import models
from django.conf import settings
from roles.models import CIO


class Announcement(models.Model):
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='announcements')
    cio = models.ForeignKey(CIO, null=True, blank=True, on_delete=models.CASCADE, related_name='announcements')
    content = models.TextField()
    restricted_to_officers = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    pinned = models.BooleanField(default=False)
    def __str__(self):
        return f"{self.created_by.username}: {self.content[:50]}"

    class Meta:
        ordering = ['-pinned', '-created_at']
