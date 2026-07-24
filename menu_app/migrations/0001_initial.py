import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Menu",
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
                ("name", models.CharField(max_length=50, unique=True, verbose_name="Menu name")),
                ("description", models.TextField(blank=True, verbose_name="Menu description")),
            ],
            options={
                "verbose_name": "Menu",
                "verbose_name_plural": "Menus",
                "ordering": ["id"],
            },
        ),
        migrations.CreateModel(
            name="ItemMenu",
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
                ("name", models.CharField(max_length=50, verbose_name="Menu item name")),
                ("description", models.TextField(blank=True, verbose_name="Menu item description")),
                ("url", models.CharField(blank=True, max_length=255, verbose_name="Explicit URL")),
                (
                    "named_url",
                    models.CharField(blank=True, max_length=100, verbose_name="Django named URL"),
                ),
                ("order", models.PositiveIntegerField(default=0, verbose_name="Order")),
                (
                    "menu",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="items",
                        to="menu_app.menu",
                        verbose_name="Menu",
                    ),
                ),
                (
                    "parent",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="children",
                        to="menu_app.itemmenu",
                        verbose_name="Parent menu item",
                    ),
                ),
            ],
            options={
                "verbose_name": "Menu item",
                "verbose_name_plural": "Menu items",
                "ordering": ["order", "id"],
            },
        ),
        migrations.AddConstraint(
            model_name="itemmenu",
            constraint=models.UniqueConstraint(
                fields=("menu", "parent", "name"),
                name="unique_item_name_per_parent",
            ),
        ),
    ]
