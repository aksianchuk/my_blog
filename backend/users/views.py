from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import IntegrityError
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import FormView, TemplateView

from users.forms import EmailChangeForm, RegisterForm
from users.utils import get_user_by_uidb64_token, send_email_confirmation

User = get_user_model()


class RegisterView(FormView):
    """Регистрация аккаунта."""

    template_name = "users/registration_form.html"
    form_class = RegisterForm
    success_url = reverse_lazy("users:registration_done")

    def form_valid(self, form):
        user = form.save()
        user.is_active = False
        user.save()
        send_email_confirmation(user, self.request, "Активируйте ваш аккаунт", "emails/registration_link.html")
        return super().form_valid(form)


class RegistrationConfirmView(View):
    """Подтверждение регистрации аккаунта."""

    def get(self, request, uidb64, token):
        user = get_user_by_uidb64_token(uidb64, token)
        if user is None:
            return render(request, "users/registration_invalid.html")
        user.is_active = True
        user.save()
        return redirect("users:registration_complete")


class EmailChangeView(LoginRequiredMixin, FormView):
    """Смена Email."""

    template_name = "users/email_change_form.html"
    form_class = EmailChangeForm
    success_url = reverse_lazy("users:email_change_done")

    def form_valid(self, form):
        user = self.request.user
        user.new_email = form.cleaned_data["new_email"]
        user.save()
        send_email_confirmation(user, self.request, "Подтверждение нового Email", "emails/email_change_link.html")
        return super().form_valid(form)


class EmailChangeDoneView(LoginRequiredMixin, TemplateView):
    """Подтверждение отправки письма для смены Email."""

    template_name = "users/email_change_done.html"


class EmailChangeConfirmView(LoginRequiredMixin, View):
    """Подтверждение смены Email."""

    def get(self, request, uidb64, token):
        user = get_user_by_uidb64_token(uidb64, token)
        if user is None:
            return render(request, "users/email_change_invalid.html")
        try:
            user.email = user.new_email
            user.new_email = None
            user.save()
        # Возникает, если два разных пользователя запросили смену Email на один и тот же адрес, и второй из них
        # попытался подтвердить его по ссылке активации.
        except IntegrityError:
            return render(request, "users/email_change_invalid.html")
        return redirect("users:email_change_complete")


class EmailChangeComplete(LoginRequiredMixin, TemplateView):
    """Подтверждение успешной смены Email."""

    template_name = "users/email_change_complete.html"
