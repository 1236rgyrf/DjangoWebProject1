from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("app", "0002_comment"),
    ]

    operations = [
        migrations.AddField(
            model_name="blog",
            name="image",
            field=models.FileField(
                default="temp.jpg",
                upload_to="blog_images/",
                verbose_name="Путь к картинке",
            ),
        ),
    ]
