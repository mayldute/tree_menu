from django.db import models
from django.core.exceptions import ValidationError
from django.urls import reverse, NoReverseMatch


class Menu(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Menu name")
    description = models.TextField(null=True, blank=True, verbose_name="Menu description")

    class Meta:
        verbose_name = "Menu"
        verbose_name_plural = 'Menus'
        ordering = ['id']

    def __str__(self):
        return self.name


class ItemMenu(models.Model):
    name = models.CharField(max_length=50, verbose_name="Menu item name")
    description = models.TextField(null=True, blank=True, verbose_name="Menu item description")
    url = models.CharField(max_length=255, null=True, blank=True, verbose_name="Explicit URL (optional)")
    named_url = models.CharField(max_length=100, null=True, blank=True, verbose_name="Named URL (optional)")

    # Manual order inside the same parent
    order = models.PositiveIntegerField(default=0, verbose_name="Order")

    parent = models.ForeignKey(
        'self', on_delete=models.CASCADE, related_name='children',
        verbose_name="Parent menu item", null=True, blank=True
    )

    menu = models.ForeignKey(
        Menu, on_delete=models.CASCADE, related_name='items',
        verbose_name="Menu to which the item belongs"
    )

    class Meta:
        verbose_name = "Menu item"
        verbose_name_plural = "Menu items"
        ordering = ['order', 'id']

    def __str__(self):
        return self.name

    # Prevent cyclic parent relationships
    def clean(self):
        parent = self.parent
        while parent:
            if parent == self:
                raise ValidationError("Menu item cannot be its own ancestor.")
            parent = parent.parent

    # Resolve URL (named > explicit)
    def get_url(self):
        if self.named_url:
            try:
                return reverse(self.named_url)
            except NoReverseMatch:
                pass
        return self.url or "#"
