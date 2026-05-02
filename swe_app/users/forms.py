from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User
from roles.models import CIO

class CustomUserCreationForm(UserCreationForm):
    cio = forms.ModelChoiceField(queryset=CIO.objects.all(), label="CIO You're Applying For")
    major = forms.CharField(max_length=100, required=False)
    graduation_year = forms.IntegerField(required=False, min_value=1900, max_value=2100)
    bio = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = (
            "username", "email", "first_name", "last_name",
            "cio", "major", "graduation_year", "bio",
        )


class ProfilePictureForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['profile_picture']