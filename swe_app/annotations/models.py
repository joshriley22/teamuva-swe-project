from django.db import models
from django.conf import settings
from files.models import FileUpload

class Annotation(models.Model):
    file = models.ForeignKey(FileUpload, on_delete=models.CASCADE, related_name='annotations')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    content = models.TextField()
    position_ref = models.CharField(max_length=255, blank=True)
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE, related_name='replies')
    resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    highlighted_text = models.TextField(null=True, blank=True)
    class Meta:
        ordering = ['created_at']

class FileShare(models.Model):
    file = models.ForeignKey(FileUpload, on_delete=models.CASCADE, related_name='shares')
    shared_with = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='shared_files')
    shared_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='files_shared_by_me')
    can_annotate = models.BooleanField(default=True)
    shared_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('file', 'shared_with')