from django.db import models


class CreatedHiddenModel(models.Model):
    """
    Абстрактная модель.

    Атрибуты:
        created_at (DateTimeField): Дата и время создания записи.
        is_hidden (BooleanField): Скрыто.
    """

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Добавлено")
    is_hidden = models.BooleanField(default=False, verbose_name="Скрыто", help_text="Поставьте галочку, чтобы скрыть")

    class Meta:
        abstract = True
