from django.db import models

HARDCODED_EXEC_ROLES = [
    ('president', 'President'),
    ('vice_president', 'Vice President'),
    ('secretary', 'Secretary'),
    ('treasurer', 'Treasurer'),
]

class CustomRole(models.Model):
    name = models.CharField(max_length=100)
    cio = models.ForeignKey('CIO', null=True, blank=True, on_delete=models.CASCADE, related_name='custom_roles')

    class Meta:
        unique_together = ('name', 'cio')

    def __str__(self):
        return self.name

# adds support for multiple CIOs
class CIO(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "CIO"
        verbose_name_plural = "CIOs"