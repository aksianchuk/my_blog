from django.contrib.auth import get_user_model
from django.db import models
from django.urls import reverse

from blog.constants import (
    CATEGORY_TITLE_DISPLAY_LIMIT,
    CATEGORY_TITLE_MAX_LENGTH,
    COMMENT_TEXT_DISPLAY_LIMIT,
    HIDDEN_COMMENT_TEXT,
    POST_TITLE_DISPLAY_LIMIT,
    POST_TITLE_MAX_LENGTH,
)
from blog.managers import PostManager
from core.models import CreatedHiddenModel

User = get_user_model()


class Category(CreatedHiddenModel):
    """
    Категория.

    Атрибуты:
        title (CharField): Заголовок.
        description (TextField): Описание.
        slug (SlugField): Идентификатор.
    """

    title = models.CharField(max_length=CATEGORY_TITLE_MAX_LENGTH, verbose_name="Заголовок")
    description = models.TextField(verbose_name="Описание")
    slug = models.SlugField(
        unique=True,
        verbose_name="Идентификатор",
        help_text="Идентификатор страницы для URL. Разрешены символы латиницы, цифры, дефис и подчеркивание.",
    )

    class Meta:
        verbose_name = "категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return self.title[:CATEGORY_TITLE_DISPLAY_LIMIT]


class Post(CreatedHiddenModel):
    """
    Пост.

    Атрибуты:
        title (CharField): Заголовок.
        text (TextField): Текст.
        pub_date (DateTimeField): Дата и время поста.
        author (User): Автор поста.
        category (Category): Категория.
        image (ImageField): Изображение.
    """

    title = models.CharField(max_length=POST_TITLE_MAX_LENGTH, verbose_name="Заголовок")
    text = models.TextField(verbose_name="Текст")
    pub_date = models.DateTimeField(
        verbose_name="Дата и время поста",
        help_text="Если установить дату и время в будущем — можно делать отложенные посты.",
    )
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Автор поста")
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, verbose_name="Категория", limit_choices_to={"is_hidden": False}
    )
    image = models.ImageField(upload_to="posts_images", blank=True, verbose_name="Изображение")

    objects = PostManager()

    class Meta:
        verbose_name = "пост"
        verbose_name_plural = "Посты"
        ordering = ("-pub_date",)
        default_related_name = "posts"

    def __str__(self):
        return self.title[:POST_TITLE_DISPLAY_LIMIT]

    def get_absolute_url(self):
        return reverse("blog:detail_post", kwargs={"pk": self.pk})


class Comment(CreatedHiddenModel):
    """
    Комментарий.

    Атрибуты:
        text (TextField): Текст.
        post (Post): Пост.
        author (User): Автор комментария.
    """

    text = models.TextField(verbose_name="Текст комментария")
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments", verbose_name="Пост")
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="comments", verbose_name="Автор комментария"
    )

    @property
    def display_text(self):
        if not self.is_hidden:
            return self.text
        return HIDDEN_COMMENT_TEXT

    class Meta:
        verbose_name = "комментарий"
        verbose_name_plural = "Комментарии"
        ordering = ("created_at",)

    def __str__(self):
        return self.text[:COMMENT_TEXT_DISPLAY_LIMIT]
