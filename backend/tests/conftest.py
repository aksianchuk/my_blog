import datetime

import pytest
from blog.models import Category, Comment, Post
from django.test import Client
from django.urls import reverse
from django.utils import timezone


@pytest.fixture
def user(django_user_model):
    password = "pass"
    user = django_user_model.objects.create_user(
        username="user",
        password=password,
        email="user@example.com",
    )
    user.raw_password = password
    return user


@pytest.fixture
def inactive_user(user):
    user.is_active = False
    user.save()
    return user


@pytest.fixture
def superuser(django_user_model):
    return django_user_model.objects.create_superuser(
        username="superuser",
        password="pass",
        email="superuser@example.com",
    )


@pytest.fixture
def user_client(user):
    client = Client()
    client.force_login(user)
    return client


@pytest.fixture
def superuser_client(superuser):
    client = Client()
    client.force_login(superuser)
    return client


@pytest.fixture
def category():
    return Category.objects.create(
        title="Категория 1",
        description="Описание 1",
        slug="category-1",
    )


@pytest.fixture
def second_category():
    return Category.objects.create(
        title="Категория 2",
        description="Описание 2",
        slug="category-2",
    )


@pytest.fixture
def valid_create_post_data(category):
    return {
        "title": "Заголовок",
        "text": "Текст",
        "pub_date": timezone.make_aware(datetime.datetime(2000, 1, 1, 0, 0)),
        "category": category.pk,
    }


@pytest.fixture
def valid_update_post_data(category):
    return {
        "title": "Новый заголовок",
        "text": "Новый текст",
        "pub_date": timezone.make_aware(datetime.datetime(2025, 10, 10, 10, 10)),
        "category": category.pk,
    }


@pytest.fixture
def valid_hide_post_data(valid_update_post_data):
    return {**valid_update_post_data, "is_hidden": True}


@pytest.fixture
def valid_add_comment_data():
    return {
        "text": "Текст",
    }


@pytest.fixture
def valid_update_comment_data():
    return {
        "text": "Новый текст",
    }


@pytest.fixture
def valid_hide_comment_data(valid_update_comment_data):
    return {**valid_update_comment_data, "is_hidden": True}


@pytest.fixture
def post(superuser, category):
    return Post.objects.create(
        title="Заголовок",
        text="Текст",
        pub_date=timezone.make_aware(datetime.datetime(2000, 1, 1, 0, 0)),
        author=superuser,
        category=category,
    )


@pytest.fixture
def post_hidden(superuser, category):
    return Post.objects.create(
        title="Скрытый",
        text="Какая-то информация",
        pub_date=timezone.make_aware(datetime.datetime(2000, 1, 1, 0, 0)),
        author=superuser,
        category=category,
        is_hidden=True,
    )


@pytest.fixture
def ten_posts(superuser, category):
    return Post.objects.bulk_create(
        [
            Post(
                title=f"Заголовок {i}",
                text=f"Текст {i}",
                pub_date=(timezone.make_aware(datetime.datetime(2000, 1, 1, 0, 0)) + datetime.timedelta(days=i)),
                author=superuser,
                category=category,
            )
            for i in range(10)
        ]
    )


@pytest.fixture
def post_second_category(superuser, second_category):
    return Post.objects.create(
        title="Заголовок",
        text="Текст",
        pub_date=timezone.make_aware(datetime.datetime(2000, 1, 1, 0, 0)),
        author=superuser,
        category=second_category,
    )


@pytest.fixture
def disable_comment_created_at_auto_now_add():
    Comment._meta.get_field("created_at").auto_now_add = False
    yield
    Comment._meta.get_field("created_at").auto_now_add = True


@pytest.fixture
def user_comment(disable_comment_created_at_auto_now_add, user, post):
    return Comment.objects.create(
        text="Текст комментария",
        post=post,
        author=user,
        created_at=timezone.make_aware(datetime.datetime(2000, 1, 1, 0, 0)),
    )


@pytest.fixture
def hidden_user_comment(user_comment):
    user_comment.is_hidden = True
    user_comment.save()
    return user_comment


@pytest.fixture
def user_ten_comments(disable_comment_created_at_auto_now_add, user, post):
    return Comment.objects.bulk_create(
        [
            Comment(
                text=f"Текст комментария {i}",
                post=post,
                author=user,
                created_at=(timezone.make_aware(datetime.datetime(2000, 1, 1, 0, 0)) + datetime.timedelta(days=i)),
            )
            for i in range(10)
        ]
    )


@pytest.fixture
def superuser_comment(disable_comment_created_at_auto_now_add, superuser, post):
    return Comment.objects.create(
        text="Текст комментария",
        post=post,
        author=superuser,
        created_at=timezone.make_aware(datetime.datetime(2000, 1, 1, 0, 0)),
    )


@pytest.fixture
def invalid_uidb64_token_kwargs():
    return {"uidb64": "invalid", "token": "invalid"}


@pytest.fixture
def login_url():
    return reverse("users:login")


@pytest.fixture
def logout_url():
    return reverse("users:logout")


@pytest.fixture
def password_change_url():
    return reverse("users:password_change")


@pytest.fixture
def password_change_done_url():
    return reverse("users:password_change_done")


@pytest.fixture
def password_reset_url():
    return reverse("users:password_reset")


@pytest.fixture
def password_reset_done_url():
    return reverse("users:password_reset_done")


@pytest.fixture
def password_reset_confirm_invalid_values_url(invalid_uidb64_token_kwargs):
    return reverse("users:password_reset_confirm", kwargs=invalid_uidb64_token_kwargs)


@pytest.fixture
def password_reset_complete_url():
    return reverse("users:password_reset_complete")


@pytest.fixture
def registration_url():
    return reverse("users:registration")


@pytest.fixture
def registration_done_url():
    return reverse("users:registration_done")


@pytest.fixture
def registration_confirm_invalid_values_url(invalid_uidb64_token_kwargs):
    return reverse("users:registration_confirm", kwargs=invalid_uidb64_token_kwargs)


@pytest.fixture
def registration_complete_url():
    return reverse("users:registration_complete")


@pytest.fixture
def email_change_url():
    return reverse("users:email_change")


@pytest.fixture
def email_change_done_url():
    return reverse("users:email_change_done")


@pytest.fixture
def email_change_confirm_invalid_values_url(invalid_uidb64_token_kwargs):
    return reverse("users:email_change_confirm", kwargs=invalid_uidb64_token_kwargs)


@pytest.fixture
def email_change_complete_url():
    return reverse("users:email_change_complete")


@pytest.fixture
def about_url():
    return reverse("pages:about")


@pytest.fixture
def rules_url():
    return reverse("pages:rules")


@pytest.fixture
def superuser_create_post_url():
    return reverse("blog:create_post")


@pytest.fixture
def detail_post_url(post):
    return reverse("blog:detail_post", kwargs={"pk": post.pk})


@pytest.fixture
def detail_post_wrong_url(post):
    return reverse("blog:detail_post", kwargs={"pk": 999})


@pytest.fixture
def detail_post_comments_url(detail_post_url):
    return detail_post_url + "#comments"


@pytest.fixture
def user_comment_detail_post_comments_url(user_comment):
    return reverse("blog:detail_post", kwargs={"pk": user_comment.post.pk}) + "#comments"


@pytest.fixture
def superuser_edit_post_url(post):
    return reverse("blog:edit_post", kwargs={"pk": post.pk})


@pytest.fixture
def superuser_delete_post_url(post):
    return reverse("blog:delete_post", kwargs={"pk": post.pk})


@pytest.fixture
def add_comment_url(post):
    return reverse("blog:add_comment", kwargs={"pk": post.pk})


@pytest.fixture
def user_edit_comment_url(user_comment):
    return reverse("blog:edit_comment", kwargs={"post_pk": user_comment.post.pk, "comment_pk": user_comment.pk})


@pytest.fixture
def superuser_edit_comment_url(superuser_comment):
    return reverse(
        "blog:edit_comment", kwargs={"post_pk": superuser_comment.post.pk, "comment_pk": superuser_comment.pk}
    )


@pytest.fixture
def user_delete_comment_url(user_comment):
    return reverse("blog:delete_comment", kwargs={"post_pk": user_comment.post.pk, "comment_pk": user_comment.pk})


@pytest.fixture
def superuser_delete_comment_url(superuser_comment):
    return reverse(
        "blog:delete_comment", kwargs={"post_pk": superuser_comment.post.pk, "comment_pk": superuser_comment.pk}
    )


@pytest.fixture
def profile_url(user):
    return reverse("blog:profile", kwargs={"username": user.username})


@pytest.fixture
def category_url(category):
    return reverse("blog:category_posts", kwargs={"category_slug": category.slug})


@pytest.fixture
def search_url():
    return reverse("blog:search")


@pytest.fixture
def index_url():
    return reverse("blog:index")
