from datetime import date

from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from .forms import BlogForm, CommentForm, FeedbackForm
from .models import Blog, Comment


def home(request):
    """Главная страница Py Web Lab."""
    context = {
        "title": "Главная",
        "year": date.today().year,
        "active_page": "home",
    }
    return render(request, "app/index.html", context)


def links(request):
    """Страница с полезными ресурсами по Python и веб-разработке."""
    context = {
        "title": "Полезные ресурсы",
        "year": date.today().year,
        "active_page": "links",
    }
    return render(request, "app/links.html", context)


def blog(request):
    """Показывает ленту статей блога в обратном хронологическом порядке."""
    posts = Blog.objects.select_related("author").all()
    context = {
        "title": "Статьи блога",
        "year": date.today().year,
        "active_page": "blog",
        "posts": posts,
    }
    return render(request, "app/blog.html", context)


def blogpost(request, id):
    """Показывает статью и комментарии; принимает комментарии авторизованных пользователей."""
    post = get_object_or_404(Blog, id=id)

    if request.method == "POST":
        if not request.user.is_authenticated:
            login_url = reverse("login")
            return redirect(f"{login_url}?next={request.path}")

        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.author = request.user
            comment.date = timezone.now()
            comment.post = post
            comment.save()
            return redirect("blogpost", id=post.id)
    else:
        form = CommentForm()

    comments = Comment.objects.filter(post=post).select_related("author").order_by("-date")
    context = {
        "title": post.title,
        "year": date.today().year,
        "active_page": "blog",
        "post": post,
        "comments": comments,
        "form": form,
    }
    return render(request, "app/blogpost.html", context)


def pool(request):
    """Отображает форму отзыва и обрабатывает отправленные данные."""
    data = None

    if request.method == "POST":
        form = FeedbackForm(request.POST)
        if form.is_valid():
            cleaned = form.cleaned_data

            content_rating = dict(FeedbackForm.SITE_RATING_CHOICES).get(
                cleaned["content_rating"], cleaned["content_rating"]
            )
            design_rating = dict(FeedbackForm.DESIGN_CHOICES).get(
                cleaned["design_rating"], cleaned["design_rating"]
            )
            topics_lookup = dict(FeedbackForm.TOPIC_CHOICES)
            selected_topics = [
                topics_lookup.get(item, item) for item in cleaned["topics"]
            ]
            frequency = dict(FeedbackForm.FREQUENCY_CHOICES).get(
                cleaned["frequency"], cleaned["frequency"]
            )
            recommend = dict(FeedbackForm.RECOMMEND_CHOICES).get(
                cleaned["recommend"], cleaned["recommend"]
            )

            data = [
                {"label": "Имя", "value": cleaned["name"]},
                {"label": "Электронная почта", "value": cleaned["email"] or "Не указана"},
                {"label": "Общая оценка сайта", "value": f"{cleaned['overall_rating']} из 5"},
                {"label": "Оценка полезности материалов", "value": content_rating},
                {"label": "Оценка оформления и навигации", "value": design_rating},
                {"label": "Интересующие темы", "value": ", ".join(selected_topics) if selected_topics else "Не выбраны"},
                {"label": "Частота посещения", "value": frequency},
                {"label": "Рекомендация сайта", "value": recommend},
                {"label": "Пожелания и замечания", "value": cleaned["wishes"] or "Не указаны"},
            ]
            form = None
    else:
        form = FeedbackForm()

    context = {
        "title": "Обратная связь",
        "year": date.today().year,
        "active_page": "pool",
        "form": form,
        "data": data,
    }
    return render(request, "app/pool.html", context)


def registration(request):
    """Отображает форму регистрации и обрабатывает данные нового пользователя."""
    if request.method == "POST":
        regform = UserCreationForm(request.POST)
        if regform.is_valid():
            user = regform.save(commit=False)
            user.is_staff = False
            user.is_active = True
            user.is_superuser = False
            user.date_joined = timezone.now()
            user.last_login = timezone.now()
            user.save()
            return redirect("home")
    else:
        regform = UserCreationForm()

    context = {
        "title": "Регистрация",
        "year": date.today().year,
        "active_page": "registration",
        "regform": regform,
    }
    return render(request, "app/registration.html", context)



@login_required
def newpost(request):
    """Позволяет суперпользователю добавить статью с изображением."""
    if not request.user.is_superuser:
        return HttpResponseForbidden(
            "Добавлять статьи может только администратор сайта."
        )

    if request.method == "POST":
        form = BlogForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect("blog")
    else:
        form = BlogForm()

    context = {
        "title": "Добавить статью",
        "year": date.today().year,
        "active_page": "newpost",
        "form": form,
    }
    return render(request, "app/newpost.html", context)


def videopost(request):
    """Показывает два коротких видео по тематике сайта."""
    context = {
        "title": "Видео",
        "year": date.today().year,
        "active_page": "videos",
    }
    return render(request, "app/videopost.html", context)
