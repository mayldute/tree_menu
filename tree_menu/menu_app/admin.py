from django.contrib import admin
from .models import Menu, ItemMenu


class ItemMenuInline(admin.TabularInline):
    model = ItemMenu
    extra = 1
    autocomplete_fields = ['parent']

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'parent':
            menu_id = request.resolver_match.kwargs.get('object_id')
            if menu_id:
                kwargs["queryset"] = ItemMenu.objects.filter(menu_id=menu_id)
            else:
                kwargs["queryset"] = ItemMenu.objects.none()
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


@admin.register(Menu)
class MenuAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)
    inlines = [ItemMenuInline]


@admin.register(ItemMenu)
class ItemMenuAdmin(admin.ModelAdmin):
    list_editable = ('order',)
    list_display = ('name', 'menu', 'parent', 'order', 'url', 'named_url')
    list_filter = ('menu',)
    search_fields = ('name', 'url', 'named_url')
    autocomplete_fields = ('menu', 'parent')

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'parent':
            menu_filter = request.GET.get("menu__id__exact")
            if menu_filter:
                kwargs["queryset"] = ItemMenu.objects.filter(menu_id=menu_filter)
            else:
                kwargs["queryset"] = ItemMenu.objects.none()
        return super().formfield_for_foreignkey(db_field, request, **kwargs)
