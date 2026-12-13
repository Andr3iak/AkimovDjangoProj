from django.urls import path

from .views import (
    AddCommentView,
    CategoryPostsView,
    CommentDeleteView,
    CommentUpdateView,
    IndexView,
    PostCreateView,
    PostDeleteView,
    PostDetailView,
    PostUpdateView,
    ProfileEditView,
    ProfileView,
)

app_name = 'blog'

urlpatterns = [
    path('', IndexView.as_view(), name='index'),
    path('posts/create/', PostCreateView.as_view(), name='create_post'),
    path(
        'posts/<int:post_id>/comment/',
        AddCommentView.as_view(),
        name='add_comment',
    ),
    path(
        'posts/<int:post_id>/edit_comment/<int:comment_id>/',
        CommentUpdateView.as_view(),
        name='edit_comment',
    ),
    path(
        'posts/<int:post_id>/delete_comment/<int:comment_id>/',
        CommentDeleteView.as_view(),
        name='delete_comment',
    ),
    path(
        'posts/<int:post_id>/edit/',
        PostUpdateView.as_view(),
        name='edit_post',
    ),
    path(
        'posts/<int:post_id>/delete/',
        PostDeleteView.as_view(),
        name='delete_post',
    ),
    path(
        'posts/<int:post_id>/',
        PostDetailView.as_view(),
        name='post_detail',
    ),
    path(
        'category/<slug:category_slug>/',
        CategoryPostsView.as_view(),
        name='category_posts',
    ),
    path(
        'profile/edit/',
        ProfileEditView.as_view(),
        name='edit_profile',
    ),
    path(
        'profile/<str:username>/',
        ProfileView.as_view(),
        name='profile',
    ),
]
