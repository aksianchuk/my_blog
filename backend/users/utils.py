from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.contrib.sites.shortcuts import get_current_site
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

User = get_user_model()


def get_user_by_uidb64_token(uidb64, token):
    """Получает пользователя по uid и токену."""

    try:
        uidb64 = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uidb64)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        return None
    if user and default_token_generator.check_token(user, token):
        return user
    return None


def send_email_confirmation(user, request, mail_subject, template_name):
    """Отправляет письмо с подтверждением действия."""

    current_site = get_current_site(request)
    message = render_to_string(
        template_name,
        {
            "user": user,
            "domain": current_site.domain,
            "uidb64": urlsafe_base64_encode(force_bytes(user.pk)),
            "token": default_token_generator.make_token(user),
        },
    )
    EmailMessage(mail_subject, message, to=[user.new_email or user.email]).send()
