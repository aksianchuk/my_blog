from django import forms
from django.contrib.auth import get_user_model

from blog.models import Comment, Post

User = get_user_model()


class PostForm(forms.ModelForm):
    """Форма добавления/редактирования/удаления поста."""

    class Meta:
        model = Post
        exclude = ("author",)
        widgets = {"pub_date": forms.DateTimeInput(format="%Y-%m-%dT%H:%M", attrs={"type": "datetime-local"})}


class CommentForm(forms.ModelForm):
    """Форма редактирования/удаления комментария к посту."""

    class Meta:
        model = Comment
        fields = ("text",)
        widgets = {"text": forms.Textarea(attrs={"cols": 10, "rows": 5})}


class StaffCommentForm(CommentForm):
    """Форма редактирования/удаления комментария к посту для автора блога."""

    class Meta(CommentForm.Meta):
        fields = ("is_hidden",) + CommentForm.Meta.fields
