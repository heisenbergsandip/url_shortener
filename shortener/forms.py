from django import forms
from django.utils import timezone
from .models import ShortURL


class URLForm(forms.ModelForm):
    custom_alias = forms.CharField(
        max_length=50,
        required=False,
        help_text='Optional: Provide a custom short URL alias',
        widget=forms.TextInput(attrs={'placeholder': 'custom-alias'})
    )
    expires_at = forms.DateTimeField(
        required=False,
        help_text='Optional: Set when this URL should stop working',
        widget=forms.DateTimeInput(attrs={
            'type': 'datetime-local',
            'placeholder': 'Select date and time'
        })
    )

    class Meta:
        model = ShortURL
        fields = ['original_url', 'custom_alias', 'expires_at']
        widgets = {
            'original_url': forms.URLInput(attrs={'placeholder': 'https://example.com/very/long/url'}),
        }
    
    def clean_expires_at(self):
        expires_at = self.cleaned_data.get('expires_at')
        if expires_at:
            # Make timezone-aware if naive (datetime-local returns naive datetime in local time)
            if timezone.is_naive(expires_at):
                # Use current timezone (from settings) to interpret the datetime
                current_tz = timezone.get_current_timezone()
                expires_at = timezone.make_aware(expires_at, timezone=current_tz)
        return expires_at

    def clean_custom_alias(self):
        custom_alias = self.cleaned_data.get('custom_alias')
        if custom_alias:
            if not custom_alias.isalnum():
                raise forms.ValidationError('Custom alias must contain only letters and numbers.')
            if ShortURL.objects.filter(short_key=custom_alias).exists():
                raise forms.ValidationError('This custom alias is already taken.')
        return custom_alias
