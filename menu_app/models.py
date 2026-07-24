from django.core.exceptions import ValidationError
from django.db import models
from django.urls import NoReverseMatch, reverse


class Menu(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Menu name")
    description = models.TextField(blank=True, verbose_name="Menu description")

    class Meta:
        ordering = ["id"]
        verbose_name = "Menu"
        verbose_name_plural = "Menus"

    def __str__(self) -> str:
        return self.name


class ItemMenu(models.Model):
    name = models.CharField(max_length=50, verbose_name="Menu item name")
    description = models.TextField(blank=True, verbose_name="Menu item description")
    url = models.CharField(max_length=255, blank=True, verbose_name="Explicit URL")
    named_url = models.CharField(max_length=100, blank=True, verbose_name="Django named URL")
    order = models.PositiveIntegerField(default=0, verbose_name="Order")
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        related_name="children",
        blank=True,
        null=True,
        verbose_name="Parent menu item",
    )
    menu = models.ForeignKey(
        Menu,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Menu",
    )

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Menu item"
        verbose_name_plural = "Menu items"
        constraints = [
            models.UniqueConstraint(
                fields=["menu", "parent", "name"],
                name="unique_item_name_per_parent",
            )
        ]

    def __str__(self) -> str:
        return self.name

    def clean(self) -> None:
        super().clean()

        if self.url and self.named_url:
            raise ValidationError(
                {"named_url": "Use either an explicit URL or a named URL, not both."}
            )

        if self.parent_id is not None:
            if self.parent_id == self.pk:
                raise ValidationError({"parent": "A menu item cannot be its own parent."})

            if self.menu_id and self.parent.menu_id != self.menu_id:
                raise ValidationError(
                    {"parent": "The parent item must belong to the same menu."}
                )

            ancestor = self.parent
            visited: set[int] = set()
            while ancestor is not None:
                if ancestor.pk == self.pk:
                    raise ValidationError(
                        {"parent": "A menu item cannot be its own ancestor."}
                    )
                if ancestor.pk in visited:
                    raise ValidationError({"parent": "A cyclic menu hierarchy is not allowed."})
                visited.add(ancestor.pk)
                ancestor = ancestor.parent

    def get_url(self) -> str:
        if self.named_url:
            try:
                return reverse(self.named_url)
            except NoReverseMatch:
                return "#"
        return self.url or "#"
