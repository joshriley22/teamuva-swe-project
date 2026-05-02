from django.db import models
from django.contrib.auth.models import AbstractUser
from roles.models import CustomRole, CIO

class User(AbstractUser):
    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.status = 'user_admin'
        super().save(*args, **kwargs)
    """
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    mail = models.EmailField()
    """
    status = models.CharField(choices=[
        ('member', 'Member'),
        ('officer', 'Officer'),
        ('user_admin', 'User Admin'),
    ], default='member')
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)
    exec_role = models.CharField(
        max_length=50,
        blank=True,
        default='',
        choices=[
            ('president', 'President'),
            ('vice_president', 'Vice President'),
            ('secretary', 'Secretary'),
            ('treasurer', 'Treasurer'),
        ],
    )
    custom_role = models.ForeignKey(
        CustomRole, null=True, blank=True, on_delete=models.SET_NULL
    )
    cio = models.ForeignKey(
        CIO, null=True, blank=True, on_delete=models.SET_NULL
    )
    available = models.CharField(max_length=100, blank=True, default='')
    major = models.CharField(max_length=100, blank=True, default='')
    graduation_year = models.PositiveIntegerField(null=True, blank=True)
    bio = models.TextField(blank=True, default='')
    is_approved = models.BooleanField(default=False)

class ExecutiveDetails(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=100)

    class Meta:
        verbose_name_plural = "Executive details"