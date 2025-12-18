from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm as BaseUserCreationForm
from django.core.exceptions import ValidationError

User = get_user_model()


class RegisterForm(BaseUserCreationForm):
    """Форма регистрации аккаунта."""

    class Meta:
        model = User
        fields = ("username", "email")


class EmailChangeForm(forms.Form):
    """Форма смены Email адреса."""

    new_email = forms.EmailField(
        label="Новый email", required=True, help_text="На него будет отправлено письмо для подтверждения."
    )

    def clean_new_email(self):
        new_email = self.cleaned_data.get("new_email")
        if User.objects.filter(email=new_email).exists():
            raise ValidationError("Этот Email уже занят.")
        return new_email
