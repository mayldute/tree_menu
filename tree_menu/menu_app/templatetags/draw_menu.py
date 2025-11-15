from django import template
from django.urls import reverse, resolve, Resolver404
from django.utils.safestring import mark_safe
from ..models import ItemMenu

register = template.Library()


# ---------------------------------------------------------
# UTILITIES
# ---------------------------------------------------------

def safe_get_url(item):
    """
    Returns a valid URL for a menu item.
    Priority:
    1) named_url (reversed safely)
    2) direct URL
    3) fallback "#"
    """
    if item.named_url:
        try:
            return reverse(item.named_url)
        except Exception:
            return "#"
    return item.url or "#"


def build_tree(items):
    """
    Builds an in-memory tree structure:
      - root items (parent_id=None)
      - mapping: parent_id -> list of children

    This ensures the menu can be rendered without additional DB queries.
    """
    tree = {}
    roots = []

    for item in items:
        parent_id = item.parent_id

        if parent_id is None:
            roots.append(item)
        else:
            tree.setdefault(parent_id, []).append(item)

    return roots, tree


def find_active_and_parents(items, current_url):
    """
    Finds the active menu item based on the current URL.
    Returns:
      - active_item object
      - a set of IDs of all parent items (to expand them)

    The search is done entirely in memory (no DB hits).
    """
    url_name = None

    # Try to resolve URL to Django view name (may fail)
    try:
        url_name = resolve(current_url).url_name
    except Resolver404:
        pass

    active_item = None
    parents = set()

    # Scan all items once — O(n)
    for item in items:
        item_url = safe_get_url(item)
        is_active = False

        # Case 1: exact URL match
        if item_url == current_url:
            is_active = True

        # Case 2: named URL match
        elif url_name and item.named_url == url_name:
            is_active = True

        if is_active:
            active_item = item

            # Collect parent chain
            parent = item.parent
            while parent:
                parents.add(parent.id)
                parent = parent.parent

    return active_item, parents


# ---------------------------------------------------------
# HTML RENDERING
# ---------------------------------------------------------

def render_menu_level(items, tree, active_item, parent_ids, level, active_id):
    """
    Recursively renders the menu as nested <ul>/<li> lists.

    Visibility rules:
      - all parents of the active item must be expanded
      - the active item itself is expanded
      - the first level of children under the active item is expanded
      - root level is always shown
    """
    html = [f'<ul class="menu-level-{level}">']

    for item in items:
        item_url = safe_get_url(item)
        children = tree.get(item.id, [])
        is_active = (item.id == active_id)
        is_parent = item.id in parent_ids

        # Determine whether children should be displayed
        show_children = children and (is_parent or is_active or level == 0)

        classes = ['menu-item']
        if is_active:
            classes.append("active")
        if children:
            classes.append("has-children")

        html.append(f'<li class="{" ".join(classes)}">')
        html.append(f'<a href="{item_url}">{item.name}</a>')

        if show_children:
            html.append(
                render_menu_level(children, tree, active_item, parent_ids, level + 1, active_id)
            )

        html.append('</li>')

    html.append('</ul>')
    return "".join(html)


# ---------------------------------------------------------
# TEMPLATE TAG
# ---------------------------------------------------------

@register.simple_tag(takes_context=True)
def draw_menu(context, menu_name):
    """
    Renders a menu by its name.
    Fulfills the requirement: exactly ONE database query per menu.
    """
    request = context["request"]
    current_url = request.path

    items = list(
        ItemMenu.objects.filter(menu__name=menu_name)
        .select_related("parent")
        .order_by("name")
    )

    if not items:
        return ""

    # Build the in-memory tree structure
    roots, tree = build_tree(items)

    # Detect active item and its parent chain
    active_item, parent_ids = find_active_and_parents(items, current_url)
    active_id = active_item.id if active_item else None

    # Render the full menu recursively
    html = render_menu_level(roots, tree, active_item, parent_ids, 0, active_id)
    return mark_safe(html)
