from django import forms
from .models import Annotation, FileShare

class AnnotationForm(forms.ModelForm):
    class Meta:
        model = Annotation
        fields = ['content', 'position_ref']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Add a comment or annotation...'}),
            'position_ref': forms.TextInput(attrs={'placeholder': 'Optional: page/section reference'}),
        }

class ShareFileForm(forms.Form):
    username = forms.CharField(max_length=150, label="Share with (username)")
    can_annotate = forms.BooleanField(required=False, initial=True, label="Allow annotations")