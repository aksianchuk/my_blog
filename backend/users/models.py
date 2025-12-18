from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Пользователь.

    Атрибуты:
        email (EmailField): Email, используемый для подтверждения адреса.
        new_email: Новый Email, используемый для подтверждения смены адреса.
    """

    email = models.EmailField(
        unique=True, help_text="Обязательное поле. На этот Email будет отправлено письмо для подтверждения."
    )
    new_email = models.EmailField(null=True)
