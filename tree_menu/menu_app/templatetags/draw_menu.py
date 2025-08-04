from django import template
from django.urls import resolve, Resolver404
from django.utils.safestring import mark_safe
from ..models import ItemMenu
from django.urls import reverse

register = template.Library()

def get_active_item(items, current_url):
    """
    Recursively searches for the active menu item and its parents.
    Returns the active item and a set of all parent IDs.
    """
    active_item = None
    parent_ids = set()
    
    for item in items:
        item_url = item.named_url and reverse(item.named_url) if item.named_url else item.url or '#'
        is_active = False
        
        if item_url == current_url:
            is_active = True
        elif item.named_url:
            try:
                resolved = resolve(current_url)
                is_active = resolved.url_name == item.named_url
            except Resolver404:
                pass
        
        if is_active:
            active_item = item
            parent = item.parent
            while parent:
                parent_ids.add(parent.id)
                parent = parent.parent
        
        children = item.children.all()
        if children:
            child_active, child_parents = get_active_item(children, current_url)
            if child_active:
                active_item = child_active
                parent_ids.add(item.id)
                parent_ids.update(child_parents)
    
    return active_item, parent_ids

def build_menu_tree(items, current_url, active_item, parent_ids, level=0):
    """
    Recursively builds the HTML for the menu tree, considering the active item and expansion.
    """
    html = f'<ul class="menu-level-{level}">'
    for item in items:
        item_url = item.named_url and reverse(item.named_url) if item.named_url else item.url or '#'
        children = item.children.all()
        is_active = active_item and item.id == active_item.id
        is_parent = item.id in parent_ids
        show_children = children and (is_active or is_parent or level == 0)
        
        li_classes = ['menu-item']
        if is_active:
            li_classes.append('active')
        if children:
            li_classes.append('has-children')
        
        html += f'<li class="{" ".join(li_classes)}">'
        html += f'<a href="{item_url}">{item.name}</a>'
        
        if show_children:
            html += build_menu_tree(children, current_url, active_item, parent_ids, level + 1)
        
        html += '</li>'
    
    html += '</ul>'
    return html

@register.simple_tag(takes_context=True)
def draw_menu(context, menu_name):
    """
    Template tag for rendering a menu by its name.
    """
    request = context['request']
    current_url = request.path

    menu_items = ItemMenu.objects.filter(
        menu__name=menu_name,
        parent__isnull=True
    ).prefetch_related('children').order_by('name')

    if not menu_items.exists():
        return ''
    
    active_item, parent_ids = get_active_item(menu_items, current_url)
    
    return mark_safe(build_menu_tree(menu_items, current_url, active_item, parent_ids))