from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.urls import reverse

from .models import Post, Category
from .forms import PostForm, UserForm

User = get_user_model()

PAGINATOR_PAGES = 10


def get_posts(**kwargs):
    return Post.objects.select_related(
        'category',
        'author',
        'location',
    ).filter(**kwargs).order_by('-pub_date')


def paginate(request, queryset, page_count=PAGINATOR_PAGES):
    paginator = Paginator(queryset, page_count)
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)


def index(request):
    template_name = 'blog/index.html'
    posts = get_posts(
        is_published=True,
        category__is_published=True,
        pub_date__lte=timezone.now()
    )
    page_obj = paginate(request, posts)

    context = {
        'page_obj': page_obj
    }

    return render(request, template_name, context)


def post_detail(request, id):
    template_name = 'blog/detail.html'

    post = get_object_or_404(
        Post,
        pk=id,
    )

    if request.user != post.author:
        post = get_object_or_404(
            Post.published(),
            pk=id
        )
    context = {
        'post': post
    }

    return render(request, template_name, context)


def category_posts(request, category_slug):
    template_name = 'blog/category.html'

    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True
    )

    posts = get_posts(
        is_published=True,
        category__is_published=True,
        pub_date__lte=timezone.now(),
        category=category
    )
    page_obj = paginate(request, posts)

    context = {
        'category': category,
        'page_obj': page_obj
    }

    return render(request, template_name, context)


def profile(request, username):
    profile = get_object_or_404(
        User,
        username=username
    )
    posts = get_posts(author=profile)
    if request.user != profile:
        posts = get_posts(
            is_published=True,
            category__is_published=True,
            pub_date__lte=timezone.now(),
            author=profile
        )

    page_obj = paginate(request, posts)
    context = {
        'profile': profile,
        'page_obj': page_obj
    }
    return render(request, 'blog/profile.html', context)


@login_required
def edit_profile(request):
    instance = get_object_or_404(
        User,
        username=request.user
    )
    form = UserForm(request.POST or None, instance=instance)

    if form.is_valid():
        form.save()
        return redirect('blog:index')

    context = {'form': form}
    return render(request, 'blog/user.html', context)


@login_required
def create_post(request):
    form = PostForm(request.POST or None, files=request.FILES or None)

    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('blog:profile', request.user)

    context = {'form': form}
    return render(request, 'blog/create.html', context)
