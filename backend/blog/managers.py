from django.db import models
from django.db.models import Count
from django.utils import timezone


class PostManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().select_related("author", "category")

    def _annotate_comment_count(self, queryset):
        return queryset.annotate(comment_count=Count("comments")).order_by("-pub_date")

    def get_all_with_comment_count(self):
        return self._annotate_comment_count(self.get_queryset())

    def get_not_hidden_with_comment_count(self):
        return self._annotate_comment_count(
            self.get_queryset().filter(pub_date__lte=timezone.now(), is_hidden=False, category__is_hidden=False)
        )
