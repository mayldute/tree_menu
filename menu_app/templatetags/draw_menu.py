from collections import defaultdict
from collections.abc import Iterable

from django import template
from django.urls import Resolver404, resolve
from django.utils.html import format_html, format_html_join
from django.utils.safestring import SafeString

from menu_app.models import ItemMenu

register = template.Library()


def build_tree(items: Iterable[ItemMenu]) -> tuple[list[ItemMenu], dict[int, list[ItemMenu]]]:
    roots: list[ItemMenu] = []
    children_by_parent: dict[int, list[ItemMenu]] = defaultdict(list)

    for item in items:
        if item.parent_id is None:
            roots.append(item)
        else:
            children_by_parent[item.parent_id].append(item)

    return roots, dict(children_by_parent)


def find_active_item(items: list[ItemMenu], current_path: str) -> ItemMenu | None:
    resolved_name: str | None = None
    try:
        match = resolve(current_path)
        resolved_name = match.view_name
    except Resolver404:
        pass

    for item in items:
        if item.get_url() == current_path:
            return item
        if resolved_name and item.named_url == resolved_name:
            return item

    return None


def collect_parent_ids(active_item: ItemMenu | None, items_by_id: dict[int, ItemMenu]) -> set[int]:
    parent_ids: set[int] = set()
    parent_id = active_item.parent_id if active_item else None

    while parent_id is not None:
        parent_ids.add(parent_id)
        parent = items_by_id.get(parent_id)
        if parent is None:
            break
        parent_id = parent.parent_id

    return parent_ids


def render_menu_level(
    items: list[ItemMenu],
    children_by_parent: dict[int, list[ItemMenu]],
    active_id: int | None,
    parent_ids: set[int],
    level: int = 0,
) -> SafeString:
    rendered_items: list[SafeString] = []

    for item in items:
        children = children_by_parent.get(item.id, [])
        is_active = item.id == active_id
        is_parent = item.id in parent_ids
        show_children = bool(children) and (level == 0 or is_active or is_parent)

        classes = ["menu-item"]
        if is_active:
            classes.append("active")
        if children:
            classes.append("has-children")

        nested_menu = (
            render_menu_level(children, children_by_parent, active_id, parent_ids, level + 1)
            if show_children
            else ""
        )

        rendered_items.append(
            format_html(
                '<li class="{}"><a href="{}">{}</a>{}</li>',
                " ".join(classes),
                item.get_url(),
                item.name,
                nested_menu,
            )
        )

    return format_html(
        '<ul class="menu-level-{}">{}</ul>',
        level,
        format_html_join("", "{}", ((item,) for item in rendered_items)),
    )


@register.simple_tag(takes_context=True)
def draw_menu(context: template.Context, menu_name: str) -> SafeString:
    request = context["request"]
    current_path = request.path_info

    items = list(
        ItemMenu.objects.filter(menu__name=menu_name).order_by("order", "id")
    )
    if not items:
        return ""

    roots, children_by_parent = build_tree(items)
    items_by_id = {item.id: item for item in items}
    active_item = find_active_item(items, current_path)
    active_id = active_item.id if active_item else None
    parent_ids = collect_parent_ids(active_item, items_by_id)

    return render_menu_level(roots, children_by_parent, active_id, parent_ids)
