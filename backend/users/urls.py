from django.contrib.auth.views import (
    LoginView,
    LogoutView,
    PasswordChangeDoneView,
    PasswordChangeView,
    PasswordResetCompleteView,
    PasswordResetConfirmView,
    PasswordResetDoneView,
    PasswordResetView,
)
from django.urls import include, path, reverse_lazy
from django.views.generic import TemplateView

from users.views import (
    EmailChangeComplete,
    EmailChangeConfirmView,
    EmailChangeDoneView,
    EmailChangeView,
    RegisterView,
    RegistrationConfirmView,
)

app_name = "users"

login_logout_urls = [
    path("login/", LoginView.as_view(template_name="users/login.html"), name="login"),
    path("logout/", LogoutView.as_view(template_name="users/logout.html"), name="logout"),
]

password_change_urls = [
    path(
        "password_change/",
        PasswordChangeView.as_view(template_name="users/password_change_form.html"),
        name="password_change",
    ),
    path(
        "password_change/done/",
        PasswordChangeDoneView.as_view(template_name="users/password_change_done.html"),
        name="password_change_done",
    ),
]

password_reset_urls = [
    path(
        "password_reset/",
        PasswordResetView.as_view(
            template_name="users/password_reset_form.html", success_url=reverse_lazy("users:password_reset_done")
        ),
        name="password_reset",
    ),
    path(
        "password_reset/done/",
        PasswordResetDoneView.as_view(template_name="users/password_reset_done.html"),
        name="password_reset_done",
    ),
    path(
        "reset/<uidb64>/<token>/",
        PasswordResetConfirmView.as_view(template_name="users/password_reset_confirm.html"),
        name="password_reset_confirm",
    ),
    path(
        "reset/done/",
        PasswordResetCompleteView.as_view(template_name="users/password_reset_complete.html"),
        name="password_reset_complete",
    ),
]

registration_urls = [
    path("registration/", RegisterView.as_view(), name="registration"),
    path(
        "registration/done/",
        TemplateView.as_view(template_name="users/registration_done.html"),
        name="registration_done",
    ),
    path("activate/<uidb64>/<token>/", RegistrationConfirmView.as_view(), name="registration_confirm"),
    path(
        "activate/done/",
        TemplateView.as_view(template_name="users/registration_complete.html"),
        name="registration_complete",
    ),
]

email_change_urls = [
    path("email_change/", EmailChangeView.as_view(), name="email_change"),
    path("email_change/done/", EmailChangeDoneView.as_view(), name="email_change_done"),
    path("change/<uidb64>/<token>/", EmailChangeConfirmView.as_view(), name="email_change_confirm"),
    path("change/done/", EmailChangeComplete.as_view(), name="email_change_complete"),
]

urlpatterns = [
    path("", include(login_logout_urls)),
    path("", include(password_change_urls)),
    path("", include(password_reset_urls)),
    path("", include(registration_urls)),
    path("", include(email_change_urls)),
]
