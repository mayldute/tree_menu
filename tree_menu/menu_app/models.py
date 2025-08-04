from django.db import models

class Menu(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Menu name")
    description = models.TextField(null=True, blank=True, verbose_name="Menu description")

    class Meta:
        verbose_name = "Menu"
        verbose_name_plural = 'Menu'
        ordering = ['id']

    def __str__(self):
        return self.name


class ItemMenu(models.Model):
    name = models.CharField(max_length=50, verbose_name="Menu item name")
    description = models.TextField(null=True, blank=True, verbose_name="Menu item description")
    url = models.URLField(null=True, blank=True, verbose_name="Page URL used to determine the active menu item (explicitly specified)")
    named_url = models.CharField(max_length=50, null=True, blank=True, verbose_name="Named URL (used to determine the active menu item)")
    
    parent = models.ForeignKey('self', on_delete=models.CASCADE, related_name='children', verbose_name="Parent menu item", null=True, blank=True)
    menu = models.ForeignKey(Menu, on_delete=models.CASCADE, related_name='items', verbose_name="Menu to which the item belongs")
    
    class Meta:
        verbose_name = "Menu item"
        verbose_name_plural = "Menu items"
        unique_together = ('name', 'menu')
        ordering = ['name']

    def __str__(self):
        return self.name
