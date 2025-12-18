from django.contrib.auth.mixins import UserPassesTestMixin
from django.shortcuts import get_object_or_404
from django.urls import reverse

from blog.models import Comment


class StaffMixin(UserPassesTestMixin):

    def test_func(self):
        return self.request.user.is_staff


class AuthorOrStaffMixin(UserPassesTestMixin):

    def test_func(self):
        self.object = self.get_object()
        return (self.object.author == self.request.user and not self.object.is_hidden) or self.request.user.is_staff


class CommentUpdateDeleteMixin:
    template_name = "blog/comment.html"

    def get_object(self):
        return get_object_or_404(Comment, pk=self.kwargs.get("comment_pk"), post_id=self.kwargs.get("post_pk"))

    def get_success_url(self):
        return reverse("blog:detail_post", kwargs={"pk": self.kwargs.get("post_pk")}) + "#comments"
