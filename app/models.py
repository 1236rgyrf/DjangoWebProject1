from django.contrib import admin
from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse
from django.utils import timezone


class Blog(models.Model):
    """Статья блога Py Web Lab."""

    title = models.CharField(
        max_length=100,
        unique_for_date="posted",
        verbose_name="Заголовок",
    )
    description = models.TextField(verbose_name="Краткое содержание")
    content = models.TextField(verbose_name="Полное содержание")
    image = models.FileField(
        upload_to="blog_images/",
        default="temp.jpg",
        verbose_name="Путь к картинке",
    )
    posted = models.DateTimeField(
        default=timezone.now,
        db_index=True,
        verbose_name="Опубликована",
    )
    author = models.ForeignKey(
        User,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="blog_posts",
        verbose_name="Автор",
    )

    def get_absolute_url(self):
        """Возвращает адрес страницы выбранной статьи."""
        return reverse("blogpost", args=[str(self.id)])

    def __str__(self):
        return self.title

    class Meta:
        db_table = "Posts"
        ordering = ["-posted"]
        verbose_name = "статья блога"
        verbose_name_plural = "статьи блога"


class Comment(models.Model):
    """Комментарий зарегистрированного пользователя к статье блога."""

    text = models.TextField(verbose_name="Комментарий")
    date = models.DateTimeField(
        default=timezone.now,
        db_index=True,
        verbose_name="Дата добавления",
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="blog_comments",
        verbose_name="Автор",
    )
    post = models.ForeignKey(
        Blog,
        on_delete=models.CASCADE,
        related_name="comments",
        verbose_name="Статья",
    )

    def __str__(self):
        return f"Комментарий пользователя {self.author} к статье «{self.post}»"

    class Meta:
        db_table = "BlogComments"
        ordering = ["-date"]
        verbose_name = "комментарий"
        verbose_name_plural = "комментарии"


# Регистрация модели Blog в административном разделе, как предусмотрено
# методическими указаниями к практической работе по теме 7.
admin.site.register(Blog)
