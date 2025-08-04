from django.contrib import admin

from .models import Menu, ItemMenu


class ItemMenuInline(admin.TabularInline):
    model = ItemMenu
    extra = 1
    autocomplete_fields = ['parent']

@admin.register(Menu)
class MenuAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)
    inlines = [ItemMenuInline]


@admin.register(ItemMenu)
class ItemMenuAdmin(admin.ModelAdmin):
    list_display = ('name', 'menu', 'parent', 'url', 'named_url')
    list_filter = ('menu',)
    search_fields = ('name', 'url', 'named_url')
    autocomplete_fields = ('menu', 'parent')