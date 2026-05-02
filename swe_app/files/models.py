from django.db import models
from users.models import User
from django.db.models.signals import post_delete
from django.dispatch import receiver

class FileUpload(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='uploads')
    file = models.FileField(upload_to='uploads/')
    name = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

@receiver(post_delete, sender=FileUpload)
def file_delete(sender, instance, **kwargs):
    if instance.file:
        instance.file.delete(save=False)
