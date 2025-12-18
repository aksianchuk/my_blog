from django.conf import settings
from django.core.cache import cache

from blog.models import Category


def date_formats(request):
    """Возвращает форматы даты используемые в проекте."""

    return {
        "DATE_FORMAT": settings.DATE_FORMAT,
        "DATETIME_ISO_FORMAT": settings.DATETIME_ISO_FORMAT,
    }


def categories(request):
    """Возвращает закэшированный список всех категорий."""

    categories_list = cache.get("categories_list")
    if categories_list is None:
        categories_list = list(Category.objects.filter(is_hidden=False))
        cache.set("categories_list", categories_list, None)  # Храним кэш бесконечно.
    return {"categories": categories_list}
