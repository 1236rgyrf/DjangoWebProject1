import os

from django import forms
from django.contrib.auth.forms import AuthenticationForm

from .models import Blog, Comment


class FeedbackForm(forms.Form):
    """Форма отзыва о сайте Py Web Lab."""

    SITE_RATING_CHOICES = [
        ("5", "5 — Отлично"),
        ("4", "4 — Хорошо"),
        ("3", "3 — Удовлетворительно"),
        ("2", "2 — Плохо"),
        ("1", "1 — Очень плохо"),
    ]

    DESIGN_CHOICES = [
        ("excellent", "Удобно и понятно"),
        ("good", "В целом удобно"),
        ("neutral", "Есть что улучшить"),
        ("poor", "Неудобно"),
    ]

    TOPIC_CHOICES = [
        ("python", "Python"),
        ("html_css", "HTML и CSS"),
        ("django", "Django"),
        ("javascript", "JavaScript"),
    ]

    FREQUENCY_CHOICES = [
        ("first", "Посещаю впервые"),
        ("sometimes", "Время от времени"),
        ("often", "Часто"),
    ]

    RECOMMEND_CHOICES = [
        ("yes", "Да"),
        ("maybe", "Возможно"),
        ("no", "Нет"),
    ]

    name = forms.CharField(
        label="Ваше имя",
        min_length=2,
        max_length=50,
        required=True,
        error_messages={
            "required": "Укажите имя.",
            "min_length": "Имя должно содержать не менее 2 символов.",
            "max_length": "Имя не должно превышать 50 символов.",
        },
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Введите ваше имя",
            "autocomplete": "name",
        }),
    )

    email = forms.EmailField(
        label="Электронная почта (необязательно)",
        required=False,
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "placeholder": "name@example.com",
            "autocomplete": "email",
        }),
    )

    overall_rating = forms.IntegerField(
        label="Общая оценка сайта от 1 до 5",
        required=True,
        min_value=1,
        max_value=5,
        error_messages={
            "required": "Укажите общую оценку сайта.",
            "min_value": "Минимальная оценка — 1.",
            "max_value": "Максимальная оценка — 5.",
            "invalid": "Введите целое число от 1 до 5.",
        },
        widget=forms.NumberInput(attrs={
            "class": "form-control",
            "min": "1",
            "max": "5",
            "step": "1",
            "placeholder": "От 1 до 5",
        }),
    )

    content_rating = forms.ChoiceField(
        label="Как вы оцениваете полезность материалов?",
        choices=SITE_RATING_CHOICES,
        widget=forms.RadioSelect(attrs={"class": "choice-control"}),
        error_messages={"required": "Выберите оценку полезности материалов."},
    )

    design_rating = forms.ChoiceField(
        label="Насколько удобны оформление и навигация?",
        choices=DESIGN_CHOICES,
        widget=forms.RadioSelect(attrs={"class": "choice-control"}),
        error_messages={"required": "Выберите оценку оформления и навигации."},
    )

    topics = forms.MultipleChoiceField(
        label="Какие темы вам интересны?",
        choices=TOPIC_CHOICES,
        required=False,
        widget=forms.CheckboxSelectMultiple(attrs={"class": "choice-control"}),
    )

    frequency = forms.ChoiceField(
        label="Как часто вы посещаете сайт?",
        choices=FREQUENCY_CHOICES,
        widget=forms.Select(attrs={"class": "form-control"}),
        error_messages={"required": "Укажите частоту посещения сайта."},
    )

    recommend = forms.ChoiceField(
        label="Порекомендовали бы вы сайт другим?",
        choices=RECOMMEND_CHOICES,
        widget=forms.RadioSelect(attrs={"class": "choice-control"}),
        error_messages={"required": "Выберите вариант ответа."},
    )

    wishes = forms.CharField(
        label="Пожелания и замечания",
        required=False,
        min_length=10,
        max_length=1000,
        error_messages={
            "min_length": "Пожелание должно содержать не менее 10 символов.",
            "max_length": "Текст не должен превышать 1000 символов.",
        },
        widget=forms.Textarea(attrs={
            "class": "form-control",
            "rows": 5,
            "placeholder": "Напишите, что можно улучшить на сайте",
        }),
    )

    def clean(self):
        """При низкой оценке требует обязательное пояснение."""
        cleaned_data = super().clean()
        overall_rating = cleaned_data.get("overall_rating")
        wishes = cleaned_data.get("wishes")

        if overall_rating is not None and overall_rating <= 2 and not wishes:
            self.add_error(
                "wishes",
                "Вы поставили сайту низкую оценку. Пожалуйста, напишите, "
                "что именно нужно улучшить (не менее 10 символов).",
            )

        return cleaned_data


class CommentForm(forms.ModelForm):
    """Форма добавления комментария к статье блога."""

    class Meta:
        model = Comment
        fields = ("text",)
        labels = {"text": "Комментарий"}
        widgets = {
            "text": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "Напишите свой комментарий...",
            }),
        }


class BootstrapAuthenticationForm(AuthenticationForm):
    """Форма входа на сайт с русскоязычными подписями."""

    username = forms.CharField(
        max_length=254,
        label="Имя пользователя",
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Введите логин",
            "autofocus": True,
            "autocomplete": "username",
        }),
    )

    password = forms.CharField(
        label="Пароль",
        strip=False,
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Введите пароль",
            "autocomplete": "current-password",
        }),
    )



class BlogForm(forms.ModelForm):
    """Форма создания статьи блога с загрузкой изображения."""

    image = forms.FileField(
        label="Изображение статьи",
        widget=forms.ClearableFileInput(attrs={
            "class": "form-control file-control",
            "accept": ".jpg,.jpeg,.png,.gif,.webp",
        }),
    )

    class Meta:
        model = Blog
        fields = ("title", "description", "image", "content")
        labels = {
            "title": "Заголовок",
            "description": "Краткое содержание",
            "content": "Полное содержание",
        }
        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Введите заголовок статьи",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Кратко опишите содержание статьи",
            }),
            "content": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 12,
                "placeholder": "Введите полный текст статьи",
            }),
        }

    def clean_image(self):
        image = self.cleaned_data["image"]
        allowed_extensions = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
        extension = os.path.splitext(image.name)[1].lower()

        if extension not in allowed_extensions:
            raise forms.ValidationError(
                "Выберите изображение в формате JPG, JPEG, PNG, GIF или WEBP."
            )

        if image.size > 5 * 1024 * 1024:
            raise forms.ValidationError("Размер изображения не должен превышать 5 МБ.")

        return image
