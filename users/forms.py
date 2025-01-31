from django import forms
from users.models import User
from django.contrib.auth.forms import AuthenticationForm


class EmailAuthenticationForm(AuthenticationForm):

    # User model uses email for authentication
    username = forms.EmailField()

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('username')
        if email:
            try:
                user = User.objects.get(email=email)
                cleaned_data['username'] = user.email
            except User.DoesNotExist:
                raise forms.ValidationError("No user with this email exists.")
        return cleaned_data
