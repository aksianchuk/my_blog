from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from blog.forms import CommentForm, PostForm, StaffCommentForm
from blog.mixins import AuthorOrStaffMixin, CommentUpdateDeleteMixin, StaffMixin
from blog.models import Category, Comment, Post

User = get_user_model()


class PostListView(ListView):
    """Последние посты."""

    paginate_by = settings.POSTS_DISPLAY_LIMIT
    template_name = "blog/index.html"

    def get_queryset(self):
        return Post.objects.get_not_hidden_with_comment_count()


class PostCreateView(LoginRequiredMixin, StaffMixin, CreateView):
    """Создание поста."""

    model = Post
    form_class = PostForm
    template_name = "blog/create.html"

    def get_success_url(self):
        return reverse("blog:profile", kwargs={"username": self.request.user.username})

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


class PostUpdateView(LoginRequiredMixin, StaffMixin, UpdateView):
    """Редактирование поста."""

    model = Post
    form_class = PostForm
    template_name = "blog/create.html"


class PostDeleteView(LoginRequiredMixin, StaffMixin, DeleteView):
    """Удаление поста."""

    model = Post
    template_name = "blog/create.html"
    success_url = reverse_lazy("blog:index")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = PostForm(instance=self.get_object())
        return context


class PostDetailView(DetailView):
    """Пост по id."""

    template_name = "blog/detail.html"
    queryset = Post.objects.all()

    def get_object(self):
        obj = super().get_object()
        if self.request.user.is_staff or (not obj.is_hidden and obj.pub_date <= timezone.now()):
            return obj
        raise Http404

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = CommentForm()
        context["comments"] = self.object.comments.select_related("author")
        return context


class PostSearchView(ListView):
    """Список постов, соответствующих поисковому запросу."""

    paginate_by = settings.POSTS_DISPLAY_LIMIT
    template_name = "blog/search.html"

    def get_queryset(self):
        query = self.request.GET.get("q")
        if query:
            return Post.objects.get_not_hidden_with_comment_count().filter(title__icontains=query)
        return Post.objects.none()


class CategoryPostListView(ListView):
    """Все посты указанной категории."""

    paginate_by = settings.POSTS_DISPLAY_LIMIT
    template_name = "blog/category.html"

    def get_queryset(self):
        self.category = get_object_or_404(Category, is_hidden=False, slug=self.kwargs["category_slug"])
        return Post.objects.get_not_hidden_with_comment_count().filter(category=self.category)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["category"] = self.category
        return context


class ProfileListView(ListView):
    """Профиль пользователя и его посты."""

    paginate_by = settings.POSTS_DISPLAY_LIMIT
    template_name = "blog/profile.html"

    def get_queryset(self):
        self.user = get_object_or_404(User, username=self.kwargs.get("username"))
        if self.request.user.is_staff:
            return Post.objects.get_all_with_comment_count().filter(author=self.user)
        return Post.objects.none()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["profile"] = self.user
        return context


class CommentCreateView(LoginRequiredMixin, CreateView):
    """Добавление комментария."""

    form_class = CommentForm
    http_method_names = ["post"]

    def form_valid(self, form):
        form.instance.author = self.request.user
        form.instance.post = get_object_or_404(Post, pk=self.kwargs["pk"])
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("blog:detail_post", kwargs={"pk": self.object.post.pk}) + "#comments"


class CommentUpdateView(LoginRequiredMixin, AuthorOrStaffMixin, CommentUpdateDeleteMixin, UpdateView):
    """Редактирование комментария."""

    def get_form_class(self):
        if self.request.user.is_staff:
            return StaffCommentForm
        return CommentForm


class CommentDeleteView(LoginRequiredMixin, AuthorOrStaffMixin, CommentUpdateDeleteMixin, DeleteView):
    """Удаление комментария."""

    model = Comment
