from http import HTTPStatus

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from pytest_django.asserts import assertRedirects

from blog.models import Comment, Post


@pytest.mark.django_db
def test_registration(client, registration_url, registration_done_url):
    """Проверяет регистрацию с валидными данными."""

    form_data = {
        "username": "new_user",
        "email": "new_user@example.com",
        "password1": "NewUserPassword!",
        "password2": "NewUserPassword!",
    }
    response = client.post(registration_url, data=form_data)
    assertRedirects(response, registration_done_url)
    user = get_user_model().objects.get(username="new_user")
    assert user.email == "new_user@example.com"
    assert user.is_active is False
    assert len(mail.outbox) == 1
    email = mail.outbox[0]
    assert "Активируйте ваш аккаунт" in email.subject
    assert "new_user@example.com" in email.to


@pytest.mark.django_db
def test_inactive_user_cannot_login(client, inactive_user, login_url):
    """Проверяет, что неактивный пользователь не может войти."""

    response = client.post(login_url, {"username": inactive_user.username, "password": inactive_user.raw_password})
    assert not response.wsgi_request.user.is_authenticated
    assert "Пожалуйста, введите правильные имя пользователя и пароль" in response.content.decode()


@pytest.mark.django_db
def test_registration_confirm(client, inactive_user, registration_complete_url):
    """Проверяет подтверждение Email после регистрации."""

    uidb64 = urlsafe_base64_encode(force_bytes(inactive_user.pk))
    token = default_token_generator.make_token(inactive_user)
    response = client.get(reverse("users:registration_confirm", kwargs={"uidb64": uidb64, "token": token}))
    assertRedirects(response, registration_complete_url)
    inactive_user.refresh_from_db()
    assert inactive_user.is_active


@pytest.mark.django_db
def test_user_cannot_create_post(user_client, superuser_create_post_url, valid_create_post_data):
    """Проверяет, что пользователь не может создать пост."""

    response = user_client.post(superuser_create_post_url, data=valid_create_post_data)
    assert response.status_code == HTTPStatus.FORBIDDEN
    assert Post.objects.count() == 0


@pytest.mark.django_db
def test_superuser_can_create_post(
    superuser_client, superuser_create_post_url, valid_create_post_data, superuser, category
):
    """Проверяет, что автор блога (суперпользователь) может создать пост."""

    response = superuser_client.post(superuser_create_post_url, data=valid_create_post_data)
    assertRedirects(response, reverse("blog:profile", kwargs={"username": superuser.username}))
    post = Post.objects.get(title=valid_create_post_data["title"])
    assert post.text == valid_create_post_data["text"]
    assert post.author == superuser
    assert post.category == category
    assert Post.objects.count() == 1


@pytest.mark.django_db
def test_user_cannot_edit_post(user_client, post, superuser_edit_post_url, valid_update_post_data):
    """Проверяет, что пользователь не может редактировать пост."""

    post_before_edit = {
        "title": post.title,
        "pub_date": post.pub_date,
        "author": post.author,
        "category": post.category,
    }
    response = user_client.post(superuser_edit_post_url, data=valid_update_post_data)
    assert response.status_code == HTTPStatus.FORBIDDEN
    post.refresh_from_db()
    assert post_before_edit["title"] == post.title
    assert post_before_edit["pub_date"] == post.pub_date
    assert post_before_edit["author"] == post.author
    assert post_before_edit["category"] == post.category


@pytest.mark.django_db
def test_superuser_can_edit_post(
    superuser_client, post, superuser_edit_post_url, valid_update_post_data, detail_post_url
):
    """Проверяет, что автор блога (суперпользователь) может редактировать пост."""

    post_before_edit = {
        "title": post.title,
        "pub_date": post.pub_date,
        "author": post.author,
        "category": post.category,
    }
    response = superuser_client.post(superuser_edit_post_url, data=valid_update_post_data)
    assertRedirects(response, detail_post_url)
    post.refresh_from_db()
    assert post_before_edit["title"] != post.title
    assert post_before_edit["pub_date"] != post.pub_date
    assert post_before_edit["author"] == post.author
    assert post_before_edit["category"] == post.category


@pytest.mark.django_db
def test_superuser_can_hide_post(
    superuser_client, post, superuser_edit_post_url, valid_hide_post_data, detail_post_url
):
    """Проверяет, что автор блога (суперпользователь) может скрыть пост."""

    response = superuser_client.post(superuser_edit_post_url, data=valid_hide_post_data)
    assertRedirects(response, detail_post_url)
    post.refresh_from_db()
    assert post.is_hidden is True


@pytest.mark.django_db
def test_user_cannot_delete_post(user_client, post, superuser_delete_post_url):
    """Проверяет, что пользователь не может удалить пост."""

    response = user_client.post(superuser_delete_post_url)
    assert response.status_code == HTTPStatus.FORBIDDEN
    assert Post.objects.filter(pk=post.pk).exists()


@pytest.mark.django_db
def test_superuser_can_delete_post(superuser_client, superuser_delete_post_url):
    """Проверяет, что автор блога (суперпользователь) может удалить пост."""

    response = superuser_client.post(superuser_delete_post_url)
    assertRedirects(response, reverse("blog:index"))
    assert Post.objects.count() == 0


@pytest.mark.django_db
def test_user_can_add_comment(
    user_client, user, post, add_comment_url, valid_add_comment_data, detail_post_comments_url
):
    """Проверяет, что пользователь может добавить комментарий."""

    response = user_client.post(add_comment_url, data=valid_add_comment_data)
    assertRedirects(response, detail_post_comments_url)
    last_comment = Comment.objects.latest("pk")
    assert last_comment.text == valid_add_comment_data["text"]
    assert last_comment.author == user
    assert last_comment.post == post


@pytest.mark.django_db
def test_user_can_edit_comment(
    user_client, user_comment, user_edit_comment_url, valid_update_comment_data, user_comment_detail_post_comments_url
):
    """Проверяет, что пользователь может редактировать свой комментарий."""

    response = user_client.post(user_edit_comment_url, data=valid_update_comment_data)
    assertRedirects(response, user_comment_detail_post_comments_url)
    user_comment.refresh_from_db()
    assert user_comment.text == valid_update_comment_data["text"]


@pytest.mark.django_db
def test_superuser_can_edit_any_comment(
    superuser_client,
    user_comment,
    user_edit_comment_url,
    valid_update_comment_data,
    user_comment_detail_post_comments_url,
):
    """Проверяет, что автор блога (суперпользователь) может редактировать любые комментарии."""

    response = superuser_client.post(user_edit_comment_url, data=valid_update_comment_data)
    assertRedirects(response, user_comment_detail_post_comments_url)
    user_comment.refresh_from_db()
    assert user_comment.text == valid_update_comment_data["text"]


@pytest.mark.django_db
def test_user_cannot_edit_other_user_comment(
    user_client, superuser_comment, superuser_edit_comment_url, valid_update_comment_data
):
    """Проверяет, что пользователь не может редактировать чужой комментарий."""

    comment_before_edit = {
        "text": superuser_comment.text,
        "author": superuser_comment.author,
        "post": superuser_comment.post,
    }
    response = user_client.post(superuser_edit_comment_url, data=valid_update_comment_data)
    assert response.status_code == HTTPStatus.FORBIDDEN
    superuser_comment.refresh_from_db()
    assert comment_before_edit["text"] == superuser_comment.text
    assert comment_before_edit["author"] == superuser_comment.author
    assert comment_before_edit["post"] == superuser_comment.post


@pytest.mark.django_db
def test_user_can_delete_own_comment(
    user_client, user_comment, user_delete_comment_url, user_comment_detail_post_comments_url
):
    """Проверяет, что пользователь может удалить свой комментарий."""

    response = user_client.post(user_delete_comment_url)
    assertRedirects(response, user_comment_detail_post_comments_url)
    assert Comment.objects.count() == 0


@pytest.mark.django_db
def test_superuser_can_delete_any_comment(
    superuser_client, user_comment, user_delete_comment_url, user_comment_detail_post_comments_url
):
    """Проверяет, что автор блога (суперпользователь) может удалять любые комментарии."""

    response = superuser_client.post(user_delete_comment_url)
    assertRedirects(response, user_comment_detail_post_comments_url)
    assert Comment.objects.count() == 0


@pytest.mark.django_db
def test_user_cannot_delete_other_user_comment(user_client, superuser_comment, superuser_delete_comment_url):
    """Проверяет, что пользователь не может удалить чужой комментарий."""

    response = user_client.post(superuser_delete_comment_url)
    assert response.status_code == HTTPStatus.FORBIDDEN
    assert Comment.objects.filter(pk=superuser_comment.pk).exists()


@pytest.mark.django_db
def test_superuser_can_hide_comment(
    superuser_client,
    user_comment,
    user_edit_comment_url,
    valid_hide_comment_data,
    user_comment_detail_post_comments_url,
):
    """Проверяет, что автор блога (суперпользователь) может скрывать любые комментарии."""

    response = superuser_client.post(user_edit_comment_url, data=valid_hide_comment_data)
    assertRedirects(response, user_comment_detail_post_comments_url)
    user_comment.refresh_from_db()
    assert user_comment.is_hidden is True


@pytest.mark.django_db
def test_user_cannot_change_email_to_existing(user_client, superuser, email_change_url):
    """Проверяет, что пользователь не может изменить Email на уже используемый."""

    response = user_client.post(email_change_url, {"new_email": superuser.email})
    assert "Этот Email уже занят." in response.content.decode()


@pytest.mark.django_db
def test_user_can_change_email(user_client, user, email_change_url, email_change_done_url):
    """Проверяет смену Email с валидными данными."""

    new_email = "new_email@example.com"
    response = user_client.post(email_change_url, data={"new_email": new_email})
    assertRedirects(response, email_change_done_url)
    user = get_user_model().objects.get(username=user.username)
    assert user.new_email == new_email
    assert len(mail.outbox) == 1
    email = mail.outbox[0]
    assert "Подтверждение нового Email" in email.subject
    assert new_email in email.to


@pytest.mark.django_db
def test_user_can_change_email_confirm(user_client, user, email_change_complete_url):
    """Проверяет подтверждение смены Email."""

    new_email = "new_email@example.com"
    user.new_email = new_email
    user.save()
    uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    response = user_client.get(reverse("users:email_change_confirm", kwargs={"uidb64": uidb64, "token": token}))
    assertRedirects(response, email_change_complete_url)
    user.refresh_from_db()
    assert user.email == new_email
    assert user.new_email is None


@pytest.mark.django_db
def test_search_query_returns_posts(client, search_url, post):
    """Проверяет, что поисковой запрос возвращает найденные посты."""

    response = client.get(search_url, {"q": post.title})
    assert response.status_code == HTTPStatus.OK
    assert post in response.context["page_obj"]


@pytest.mark.django_db
def test_search_empty_query_returns_nothing(client, search_url, post):
    """Проверяет, что пустой поисковой запрос ничего не возвращает."""

    response = client.get(search_url, {"q": ""})
    assert response.status_code == HTTPStatus.OK
    assert post not in response.context["page_obj"]
