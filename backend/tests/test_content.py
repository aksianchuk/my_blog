import pytest
from django.conf import settings
from django.core.cache import cache
from django.test import override_settings
from django.utils.formats import date_format

from blog.constants import HIDDEN_COMMENT_TEXT


@pytest.mark.django_db
def test_displays_main_content_on_post_detail_page(client, post, detail_post_url):
    """Проверяет, что страница поста показывает ключевой контент."""

    response = client.get(detail_post_url)
    content = response.content.decode()
    assert post.title in content
    assert post.text in content
    assert date_format(post.pub_date, format=settings.DATE_FORMAT) in content
    assert post.category.title in content
    assert post.author.username in content


def test_anonymous_has_no_comment_form_on_post_detail_page(client, detail_post_url):
    """Проверяет, что анонимный пользователь не видит форму комментария."""

    response = client.get(detail_post_url)
    content = response.content.decode()
    assert 'id="comment-form"' not in content


def test_user_have_comment_form_on_post_detail_page(user_client, detail_post_url):
    """Проверяет, что пользователь видит форму комментария."""

    response = user_client.get(detail_post_url)
    content = response.content.decode()
    assert 'id="comment-form"' in content


@pytest.mark.django_db
def test_comments_displayed_on_post_detail_page(client, detail_post_url, user_comment):
    """Проверяет, что комментарии отображаются."""

    response = client.get(detail_post_url)
    content = response.content.decode()
    assert user_comment.text in content
    assert user_comment.author.username in content
    assert date_format(user_comment.created_at, format=settings.DATE_FORMAT) in content


@pytest.mark.django_db
def test_comments_order_displayed_on_post_detail_page(client, post, user_ten_comments, detail_post_url):
    """
    Проверяет, что комментарии:
    1. Сортируются по возрастанию даты (старые в начале, новые в конце).
    2. Отображаются на странице в том же порядке.
    """

    response = client.get(detail_post_url)
    content = response.content.decode()
    dates = [comment.created_at for comment in response.context["comments"]]
    sorted_dates = sorted(dates)
    assert dates == sorted_dates
    texts = [comment.text for comment in response.context["comments"]]
    last_index = -1
    for text in texts:
        index = content.find(text)
        assert index > last_index
        last_index = index


@pytest.mark.django_db
def test_hidden_comment_have_special_text_on_post_detail_page(client, detail_post_url, hidden_user_comment):
    """Проверят, что вместо текста скрытого комментария отображается специальный текст."""

    response = client.get(detail_post_url)
    content = response.content.decode()
    assert HIDDEN_COMMENT_TEXT in content


@pytest.mark.django_db
def test_user_can_see_own_email_on_profile_page(user_client, profile_url, user):
    """Проверяет, что пользователь видит свой Email в профиле."""

    response = user_client.get(profile_url)
    content = response.content.decode()
    assert user.username in content
    assert user.email in content


@pytest.mark.django_db
def test_anonymous_cant_see_email_on_profile_page(client, profile_url, user):
    """Проверяет, что анонимный пользователь не видит Email в профиле."""

    response = client.get(profile_url)
    content = response.content.decode()
    assert user.email not in content


@pytest.mark.django_db
def test_displays_category_info_on_category_page(client, category, category_url):
    """Проверяет, что страница категории отображает название и описание."""

    response = client.get(category_url)
    content = response.content.decode()
    assert category.title in content
    assert category.description in content


@pytest.mark.django_db
def test_shows_only_its_posts_on_category_page(
    client, category, second_category, category_url, post, post_second_category
):
    """Проверят, что страница категории отображает только посты соответсвующие данной категории."""

    response = client.get(category_url)
    assert post in response.context["page_obj"]
    assert post_second_category not in response.context["page_obj"]


@override_settings(
    CACHES={
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
            "LOCATION": "test-cache",
        }
    }
)
@pytest.mark.django_db
def test_category_block_displayed_cached_categories(client, index_url, category, second_category):
    """Проверят, что блок с категориями отображает все категории."""

    cache.delete("categories_list")
    response = client.get(index_url)
    categories = response.context["categories"]
    assert category in categories
    assert second_category in categories


@pytest.mark.django_db
def test_only_five_posts_visible_on_index_page(client, index_url, ten_posts):
    """Проверяет правильное количество постов на главной странице."""

    response = client.get(index_url)
    assert len(response.context["page_obj"]) == settings.POSTS_DISPLAY_LIMIT


@pytest.mark.django_db
def test_posts_order_displayed_on_index_page(client, ten_posts, index_url):
    """
    Проверяет, что посты на главной странице:
    1. Сортируются по убыванию даты (новые в начале, старые в конце).
    2. Отображаются на странице в том же порядке.
    """

    response = client.get(index_url)
    content = response.content.decode()
    page_obj = response.context["page_obj"]
    dates = [post.pub_date for post in page_obj]
    sorted_dates = sorted(dates, reverse=True)
    assert dates == sorted_dates
    texts = [post.text for post in page_obj]
    last_index = -1
    for text in texts:
        index = content.find(text)
        assert index > last_index
        last_index = index


@pytest.mark.django_db
def test_hidden_posts_not_displayed_on_index_page(client, index_url, post, post_hidden):
    """Проверяет, что на главной странице отображаются только опубликованные посты."""

    response = client.get(index_url)
    page_obj = response.context["page_obj"]
    assert post in page_obj
    assert post_hidden not in page_obj
    content = response.content.decode()
    assert post.title in content
    assert post_hidden.title not in content


@pytest.mark.django_db
def test_search_block_displayed_on_index_page(client, index_url):
    """Проверяет, что анонимные пользователи видят блок поиска на главной странице."""

    response = client.get(index_url)
    content = response.content.decode()
    assert 'id="search-form"' in content


@pytest.mark.django_db
def test_search_results_displayed_on_search_page(client, search_url, post):
    """Проверяет, что анонимные пользователи видят найденный посты при поиске."""

    response = client.get(search_url, {"q": post.title})
    content = response.content.decode()
    assert post.title in content
    assert post.text in content
    assert date_format(post.pub_date, format=settings.DATE_FORMAT) in content
    assert post.category.title in content
    assert post.author.username in content
