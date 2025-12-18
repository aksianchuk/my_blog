from http import HTTPStatus

import pytest
from pytest_django.asserts import assertRedirects


@pytest.mark.django_db
@pytest.mark.parametrize(
    "client_name, url_name, expected_status",
    (
        ("client", "login_url", HTTPStatus.OK),
        ("client", "logout_url", HTTPStatus.METHOD_NOT_ALLOWED),
        ("user_client", "password_change_url", HTTPStatus.OK),
        ("user_client", "password_change_done_url", HTTPStatus.OK),
        ("client", "password_reset_url", HTTPStatus.OK),
        ("client", "password_reset_done_url", HTTPStatus.OK),
        ("client", "password_reset_confirm_invalid_values_url", HTTPStatus.OK),
        ("client", "password_reset_complete_url", HTTPStatus.OK),
        ("client", "registration_url", HTTPStatus.OK),
        ("client", "registration_done_url", HTTPStatus.OK),
        ("client", "registration_confirm_invalid_values_url", HTTPStatus.OK),
        ("client", "registration_complete_url", HTTPStatus.OK),
        ("user_client", "email_change_url", HTTPStatus.OK),
        ("user_client", "email_change_done_url", HTTPStatus.OK),
        ("user_client", "email_change_confirm_invalid_values_url", HTTPStatus.OK),
        ("user_client", "email_change_complete_url", HTTPStatus.OK),
        ("client", "about_url", HTTPStatus.OK),
        ("client", "rules_url", HTTPStatus.OK),
        ("user_client", "superuser_create_post_url", HTTPStatus.FORBIDDEN),
        ("superuser_client", "superuser_create_post_url", HTTPStatus.OK),
        ("client", "detail_post_url", HTTPStatus.OK),
        ("client", "detail_post_wrong_url", HTTPStatus.NOT_FOUND),
        ("user_client", "superuser_edit_post_url", HTTPStatus.FORBIDDEN),
        ("superuser_client", "superuser_edit_post_url", HTTPStatus.OK),
        ("user_client", "superuser_delete_post_url", HTTPStatus.FORBIDDEN),
        ("superuser_client", "superuser_delete_post_url", HTTPStatus.OK),
        ("user_client", "user_edit_comment_url", HTTPStatus.OK),
        ("superuser_client", "superuser_edit_comment_url", HTTPStatus.OK),
        ("user_client", "user_delete_comment_url", HTTPStatus.OK),
        ("superuser_client", "superuser_delete_comment_url", HTTPStatus.OK),
        ("client", "profile_url", HTTPStatus.OK),
        ("client", "category_url", HTTPStatus.OK),
        ("client", "search_url", HTTPStatus.OK),
        ("client", "index_url", HTTPStatus.OK),
    ),
)
def test_routes(client_name, url_name, expected_status, request):
    """Проверяет доступность страниц разными пользователями."""

    client = request.getfixturevalue(client_name)
    url = request.getfixturevalue(url_name)
    response = client.get(url)
    assert response.status_code == expected_status


@pytest.mark.parametrize(
    "url_name",
    (
        "password_change_url",
        "password_change_done_url",
        "email_change_url",
        "email_change_done_url",
        "email_change_confirm_invalid_values_url",
        "superuser_create_post_url",
        "superuser_edit_post_url",
        "superuser_delete_post_url",
        "add_comment_url",
        "user_edit_comment_url",
        "user_delete_comment_url",
    ),
)
def test_redirects_for_anonymous(url_name, client, request, login_url):
    """Проверяет перенаправление на страницу входа для анонимных пользователей."""

    target_url = request.getfixturevalue(url_name)
    response = client.get(target_url)
    assertRedirects(response, f"{login_url}?next={target_url}")
