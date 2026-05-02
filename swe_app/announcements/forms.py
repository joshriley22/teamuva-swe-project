from django import forms
from .models import Announcement


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['content', 'restricted_to_officers']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Write your announcement...'}),
        }
        labels = {
            'restricted_to_officers': 'Officers only',
        }
