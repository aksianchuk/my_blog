from http import HTTPStatus

from django.shortcuts import render


def csrf_failure(request, reason=""):
    """Отображает страницу 403 при ошибке CSRF."""

    return render(request, "pages/403.html", status=HTTPStatus.FORBIDDEN)


def permission_denied(request, exception=None):
    """Отображает страницу "403"."""

    return render(request, "pages/403.html", status=HTTPStatus.FORBIDDEN)


def page_not_found(request, exception):
    """Отображает страницу "404"."""

    return render(request, "pages/404.html", status=HTTPStatus.NOT_FOUND)


def internal_server_error(request):
    """Отображает страницу "500"."""

    return render(request, "pages/500.html", status=HTTPStatus.INTERNAL_SERVER_ERROR)
