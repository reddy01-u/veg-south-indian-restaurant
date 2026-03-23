from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("restaurant", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="menuitem",
            name="image_url",
            field=models.CharField(
                blank=True,
                default="",
                help_text="Use a /static/... path or a full image URL for the dish image.",
                max_length=255,
            ),
        ),
    ]
