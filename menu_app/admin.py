from django.contrib import admin

from .models import ItemMenu, Menu


class ItemMenuInline(admin.TabularInline):
    model = ItemMenu
    extra = 0
    fields = ("name", "parent", "order", "url", "named_url")
    ordering = ("order", "id")


@admin.register(Menu)
class MenuAdmin(admin.ModelAdmin):
    list_display = ("name", "description")
    search_fields = ("name",)
    inlines = (ItemMenuInline,)


@admin.register(ItemMenu)
class ItemMenuAdmin(admin.ModelAdmin):
    list_display = ("name", "menu", "parent", "order", "url", "named_url")
    list_editable = ("order",)
    list_filter = ("menu",)
    search_fields = ("name", "url", "named_url")
    autocomplete_fields = ("menu", "parent")
    ordering = ("menu", "parent", "order", "id")
