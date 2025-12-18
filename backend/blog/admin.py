from django.contrib import admin
from django.core.cache import cache

from blog.models import Category, Comment, Post


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "description",
        "is_hidden",
        "created_at",
    )
    list_editable = ("is_hidden",)

    def save_model(self, request, obj, form, change):
        if change and "is_hidden" in form.changed_data and not obj.is_hidden:
            Post.objects.filter(category=obj).update(category=None, is_hidden=True)
        super().save_model(request, obj, form, change)
        cache.delete("categories_list")

    def delete_model(self, request, obj):
        Post.objects.filter(category=obj).update(category=None, is_hidden=True)
        super().delete_model(request, obj)
        cache.delete("categories_list")

    def delete_queryset(self, request, queryset):
        Post.objects.filter(category__in=queryset).update(category=None, is_hidden=True)
        super().delete_queryset(request, queryset)
        cache.delete("categories_list")


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = (
        "pub_date",
        "title",
        "text",
        "category",
        "author",
        "is_hidden",
    )
    list_editable = (
        "category",
        "author",
        "is_hidden",
    )


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = (
        "text",
        "post",
        "author",
        "created_at",
        "is_hidden",
    )
    list_editable = ("is_hidden",)
