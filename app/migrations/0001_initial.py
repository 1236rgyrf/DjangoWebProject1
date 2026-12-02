# Generated for the Blog model in practical work 7.
import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Blog",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "title",
                    models.CharField(
                        max_length=100,
                        unique_for_date="posted",
                        verbose_name="Заголовок",
                    ),
                ),
                (
                    "description",
                    models.TextField(verbose_name="Краткое содержание"),
                ),
                (
                    "content",
                    models.TextField(verbose_name="Полное содержание"),
                ),
                (
                    "posted",
                    models.DateTimeField(
                        db_index=True,
                        default=django.utils.timezone.now,
                        verbose_name="Опубликована",
                    ),
                ),
                (
                    "author",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="blog_posts",
                        to=settings.AUTH_USER_MODEL,
                        verbose_name="Автор",
                    ),
                ),
            ],
            options={
                "verbose_name": "статья блога",
                "verbose_name_plural": "статьи блога",
                "db_table": "Posts",
                "ordering": ["-posted"],
            },
        ),
    ]
