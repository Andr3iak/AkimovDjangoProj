from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, QuerySet
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views import View
from django.views.generic import (
    CreateView, DeleteView, DetailView, UpdateView,
)

from core.constants import POSTS_BY_PAGE

from .forms import CommentForm, PostForm, ProfileEditForm, RegistrationForm
from .models import Category, Comment, Post

User = get_user_model()


# ---------- Общие функции (п.9, 10, 13 Р.1; п.3, 4, 7 Р.2) ----------

def get_posts_with_comments(
    posts: QuerySet | None = None,
    is_published_filter: bool = True,
) -> QuerySet:
    """Дополняет набор постов числом комментариев и (опционально)
    фильтрует по опубликованности. Сортировка — из модели через _meta.
    """
    if posts is None:
        posts = Post.objects.all()
    qs = (
        posts
        .select_related('author', 'category', 'location')
        .annotate(comment_count=Count('comments'))
    )
    if is_published_filter:
        qs = qs.filter(
            is_published=True,
            pub_date__lte=timezone.now(),
            category__is_published=True,
        )
    return qs.order_by(*Post._meta.ordering)


def paginate_page(request, queryset, per_page=POSTS_BY_PAGE):
    """Возвращает одну страницу пагинатора (п.11 Раздела 1)."""
    return Paginator(queryset, per_page).get_page(request.GET.get('page'))


# ---------- Главная ----------
class IndexView(View):
    template_name = 'blog/index.html'

    def get(self, request):
        page_obj = paginate_page(request, get_posts_with_comments())
        return render(request, self.template_name, {'page_obj': page_obj})


# ---------- Детальная публикация (п.5 Раздела 2, п.16 Раздела 1) ----------
class PostDetailView(DetailView):
    model = Post
    template_name = 'blog/detail.html'
    pk_url_kwarg = 'post_id'
    context_object_name = 'post'

    def get_object(self, queryset=None):
        post = get_object_or_404(Post, pk=self.kwargs['post_id'])
        if post.author == self.request.user:
            return post
        return get_object_or_404(
            get_posts_with_comments(), pk=self.kwargs['post_id']
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = CommentForm()
        context['comments'] = self.object.comments.select_related('author')
        return context


# ---------- Категория (п.6 Раздела 2: через category.posts) ----------
class CategoryPostsView(View):
    template_name = 'blog/category.html'

    def get(self, request, category_slug):
        category = get_object_or_404(
            Category,
            slug=category_slug,
            is_published=True,
        )
        page_obj = paginate_page(
            request, get_posts_with_comments(posts=category.posts)
        )
        return render(
            request,
            self.template_name,
            {'category': category, 'page_obj': page_obj},
        )


# ---------- Профиль (п.12 Р.1; п.6 Р.2: через user.posts) ----------
class ProfileView(View):
    template_name = 'blog/profile.html'

    def get(self, request, username):
        profile_user = get_object_or_404(User, username=username)
        if request.user == profile_user:
            # Хозяин видит все свои посты — фильтр по опубликованности не нужен
            posts = get_posts_with_comments(
                posts=profile_user.posts,
                is_published_filter=False,
            )
        else:
            posts = get_posts_with_comments(posts=profile_user.posts)
        return render(
            request,
            self.template_name,
            {
                'profile': profile_user,
                'username': profile_user.username,
                'page_obj': paginate_page(request, posts),
            },
        )


# ---------- Создание/редактирование/удаление поста ----------
@method_decorator(login_required, name='dispatch')
class PostCreateView(CreateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse(
            'blog:profile', kwargs={'username': self.request.user.username}
        )


@method_decorator(login_required, name='dispatch')
class _PostAuthorOnlyMixin:
    """Пускает только автора; не-автора редиректит на просмотр поста."""

    def get_object(self, queryset=None):
        return get_object_or_404(Post, pk=self.kwargs['post_id'])

    def dispatch(self, request, *args, **kwargs):
        post = self.get_object()
        if post.author != request.user:
            return redirect('blog:post_detail', post_id=post.pk)
        return super().dispatch(request, *args, **kwargs)


class PostUpdateView(_PostAuthorOnlyMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'
    pk_url_kwarg = 'post_id'

    def get_success_url(self):
        return reverse('blog:post_detail', kwargs={'post_id': self.object.pk})


class PostDeleteView(_PostAuthorOnlyMixin, DeleteView):
    model = Post
    template_name = 'blog/create.html'
    pk_url_kwarg = 'post_id'

    def get_success_url(self):
        return reverse(
            'blog:profile', kwargs={'username': self.request.user.username}
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Шаблон create.html для ветки /delete/ рендерит form.instance.*
        context['form'] = PostForm(instance=self.object)
        return context


# ---------- Комментарии ----------
@method_decorator(login_required, name='dispatch')
class AddCommentView(CreateView):
    model = Comment
    form_class = CommentForm

    def form_valid(self, form):
        post = get_object_or_404(Post, pk=self.kwargs['post_id'])
        form.instance.post = post
        form.instance.author = self.request.user
        return super().form_valid(form)

    def form_invalid(self, form):
        return redirect('blog:post_detail', post_id=self.kwargs['post_id'])

    def get(self, request, *args, **kwargs):
        return redirect('blog:post_detail', post_id=self.kwargs['post_id'])

    def get_success_url(self):
        return reverse(
            'blog:post_detail', kwargs={'post_id': self.kwargs['post_id']}
        )


@method_decorator(login_required, name='dispatch')
class _CommentAuthorOnlyMixin:
    """Пускает только автора комментария."""

    def get_object(self, queryset=None):
        return get_object_or_404(Comment, pk=self.kwargs['comment_id'])

    def dispatch(self, request, *args, **kwargs):
        comment = self.get_object()
        if comment.author != request.user:
            return redirect('blog:post_detail', post_id=comment.post_id)
        return super().dispatch(request, *args, **kwargs)


class CommentUpdateView(_CommentAuthorOnlyMixin, UpdateView):
    model = Comment
    form_class = CommentForm
    template_name = 'blog/comment.html'
    pk_url_kwarg = 'comment_id'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment'] = self.object
        return context

    def get_success_url(self):
        return reverse(
            'blog:post_detail', kwargs={'post_id': self.object.post_id}
        )


class CommentDeleteView(_CommentAuthorOnlyMixin, DeleteView):
    model = Comment
    template_name = 'blog/comment.html'
    pk_url_kwarg = 'comment_id'
    # form_class НЕ задаём — тест требует отсутствия формы в контексте

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment'] = self.object
        return context

    def get_success_url(self):
        return reverse(
            'blog:post_detail', kwargs={'post_id': self.object.post_id}
        )


# ---------- Профиль / регистрация ----------
@method_decorator(login_required, name='dispatch')
class ProfileEditView(UpdateView):
    model = User
    form_class = ProfileEditForm
    template_name = 'blog/user.html'

    def get_object(self):
        return self.request.user

    def get_success_url(self):
        return reverse(
            'blog:profile', kwargs={'username': self.object.username}
        )


class RegistrationView(CreateView):
    form_class = RegistrationForm
    template_name = 'registration/registration_form.html'
    success_url = reverse_lazy('login')
