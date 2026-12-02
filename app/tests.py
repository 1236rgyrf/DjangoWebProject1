from datetime import timedelta

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .forms import CommentForm, FeedbackForm
from .models import Blog, Comment


class FeedbackFormTests(TestCase):
    """Проверки формы обратной связи, включая дополнительную валидацию."""

    def valid_data(self, **overrides):
        data = {
            "name": "Тестовый пользователь",
            "email": "",
            "overall_rating": "5",
            "content_rating": "5",
            "design_rating": "excellent",
            "topics": ["python", "django"],
            "frequency": "sometimes",
            "recommend": "yes",
            "wishes": "",
        }
        data.update(overrides)
        return data

    def test_high_rating_without_wishes_is_valid(self):
        form = FeedbackForm(data=self.valid_data())
        self.assertTrue(form.is_valid(), form.errors.as_text())

    def test_low_rating_without_wishes_is_invalid(self):
        form = FeedbackForm(data=self.valid_data(overall_rating="2"))
        self.assertFalse(form.is_valid())
        self.assertIn("wishes", form.errors)

    def test_low_rating_with_wishes_is_valid(self):
        form = FeedbackForm(data=self.valid_data(
            overall_rating="1",
            wishes="Добавьте больше учебных примеров.",
        ))
        self.assertTrue(form.is_valid(), form.errors.as_text())

    def test_short_wishes_are_invalid(self):
        form = FeedbackForm(data=self.valid_data(wishes="Плохо"))
        self.assertFalse(form.is_valid())
        self.assertIn("wishes", form.errors)

    def test_rating_outside_allowed_range_is_invalid(self):
        form = FeedbackForm(data=self.valid_data(overall_rating="6"))
        self.assertFalse(form.is_valid())
        self.assertIn("overall_rating", form.errors)


class BlogModelTests(TestCase):
    """Проверки модели статьи блога и связи с пользователем."""

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="blog_author",
            password="Strong-test-password-123",
        )
        self.post = Blog.objects.create(
            title="Основы Python",
            description="Краткое описание учебной статьи.",
            content="Полный текст учебной статьи.",
            author=self.user,
        )

    def test_string_representation_returns_title(self):
        self.assertEqual(str(self.post), "Основы Python")

    def test_author_is_linked_to_user(self):
        self.assertEqual(self.post.author, self.user)
        self.assertEqual(self.user.blog_posts.count(), 1)

    def test_author_can_be_empty(self):
        post_without_author = Blog.objects.create(
            title="Статья без автора",
            description="Краткое содержание.",
            content="Полное содержание.",
        )
        self.assertIsNone(post_without_author.author)

    def test_get_absolute_url(self):
        self.assertEqual(
            self.post.get_absolute_url(),
            reverse("blogpost", args=[self.post.id]),
        )


class CommentModelAndFormTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="comment_author",
            password="Strong-test-password-123",
        )
        self.post = Blog.objects.create(
            title="Статья для комментариев",
            description="Краткое описание.",
            content="Полный текст.",
        )

    def test_comment_form_contains_only_text_field(self):
        form = CommentForm()
        self.assertEqual(list(form.fields), ["text"])

    def test_comment_is_registered_in_admin(self):
        self.assertTrue(admin.site.is_registered(Comment))

    def test_comment_is_linked_to_author_and_post(self):
        comment = Comment.objects.create(
            text="Полезная статья!",
            author=self.user,
            post=self.post,
        )
        self.assertEqual(comment.author, self.user)
        self.assertEqual(comment.post, self.post)
        self.assertEqual(self.post.comments.count(), 1)

    def test_comments_are_ordered_newest_first(self):
        older = Comment.objects.create(
            text="Более ранний комментарий",
            author=self.user,
            post=self.post,
            date=timezone.now() - timedelta(days=1),
        )
        newer = Comment.objects.create(
            text="Более новый комментарий",
            author=self.user,
            post=self.post,
            date=timezone.now(),
        )
        self.assertEqual(list(self.post.comments.all()), [newer, older])


class BlogPageTests(TestCase):
    def setUp(self):
        self.post = Blog.objects.create(
            title="Введение в Django",
            description="Краткое описание статьи о Django.",
            content="Полное содержание статьи о Django.",
            posted=timezone.now(),
        )
        self.user = get_user_model().objects.create_user(
            username="reader",
            password="Strong-test-password-123",
        )

    def test_blog_page_opens_and_shows_post(self):
        response = self.client.get(reverse("blog"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Введение в Django")
        self.assertContains(response, "Читать далее")

    def test_blogpost_page_opens_and_shows_content(self):
        response = self.client.get(self.post.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Полное содержание статьи о Django.")
        self.assertContains(response, "Назад к списку статей")

    def test_missing_post_returns_404(self):
        response = self.client.get(reverse("blogpost", args=[999999]))
        self.assertEqual(response.status_code, 404)

    def test_anonymous_visitor_can_read_post_but_sees_login_notice(self):
        response = self.client.get(self.post.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "необходимо войти")
        self.assertNotContains(response, "Отправить комментарий")

    def test_anonymous_user_cannot_submit_comment(self):
        response = self.client.post(
            self.post.get_absolute_url(),
            {"text": "Попытка отправить комментарий без входа."},
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)
        self.assertEqual(Comment.objects.count(), 0)

    def test_authenticated_user_can_submit_comment(self):
        self.client.force_login(self.user)
        response = self.client.post(
            self.post.get_absolute_url(),
            {"text": "Спасибо за понятное объяснение Django!"},
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Спасибо за понятное объяснение Django!")
        comment = Comment.objects.get()
        self.assertEqual(comment.author, self.user)
        self.assertEqual(comment.post, self.post)

    def test_authenticated_user_sees_comment_form(self):
        self.client.force_login(self.user)
        response = self.client.get(self.post.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Добавить комментарий")
        self.assertContains(response, "Отправить комментарий")

    def test_home_page_contains_carousel(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "data-carousel")
        self.assertContains(response, "banner-python.jpg")
        self.assertContains(response, "banner-django.jpg")
        self.assertContains(response, "banner-webdesign.jpg")
