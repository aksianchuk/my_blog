from django.urls import include, path

from blog import views

app_name = "blog"

posts_urls = [
    path("create/", views.PostCreateView.as_view(), name="create_post"),
    path("<int:pk>/", views.PostDetailView.as_view(), name="detail_post"),
    path("<int:pk>/edit/", views.PostUpdateView.as_view(), name="edit_post"),
    path("<int:pk>/delete/", views.PostDeleteView.as_view(), name="delete_post"),
    path("<int:pk>/add_comment/", views.CommentCreateView.as_view(), name="add_comment"),
    path("<int:post_pk>/edit_comment/<int:comment_pk>/", views.CommentUpdateView.as_view(), name="edit_comment"),
    path("<int:post_pk>/delete_comment/<int:comment_pk>/", views.CommentDeleteView.as_view(), name="delete_comment"),
]

urlpatterns = [
    path("posts/", include(posts_urls)),
    path("profile/<str:username>/", views.ProfileListView.as_view(), name="profile"),
    path("category/<slug:category_slug>/", views.CategoryPostListView.as_view(), name="category_posts"),
    path("search/", views.PostSearchView.as_view(), name="search"),
    path("", views.PostListView.as_view(), name="index"),
]
