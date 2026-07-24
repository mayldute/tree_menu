# Django Tree Menu

A reusable Django application that stores hierarchical menus in the database and renders each menu with exactly one SQL query.

## Features

- Menu items are stored in the database.
- Menus are editable in Django admin.
- Multiple independent menus can be rendered on the same page.
- Supports explicit URLs and Django named URLs.
- Detects the active menu item from the current request path.
- Expands the active item's parent chain and its immediate children.
- Uses one database query per rendered menu, regardless of nesting depth.
- Escapes menu labels and URLs safely.
- Validates cross-menu parents and cyclic parent relationships.
- Includes tests for rendering, ordering, validation, escaping, and query count.

## Stack

- Python 3.12+
- Django 5.2+
- uv
- SQLite by default, optional PostgreSQL
- pytest and pytest-django
- Ruff

## Installation

```bash
git clone https://github.com/mayldute/django_tree_menu
cd django-tree-menu
uv sync --dev
cp .env.example .env
uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py runserver
```

Open Django admin at `http://127.0.0.1:8000/admin/` and create a menu named `main_menu`.

## PostgreSQL

Install the optional PostgreSQL dependency group:

```bash
uv sync --dev --group postgres
```

Then set in `.env`:

```env
# ==========================================================
# Django
# ==========================================================

DEBUG=True
SECRET_KEY=your-secret-key
ALLOWED_HOSTS=localhost,127.0.0.1

# ==========================================================
# Database (PostgreSQL)
# ==========================================================

DB_NAME=tree_menu
DB_USER=postgres
DB_PASS=postgres
DB_HOST=localhost
DB_PORT=5432
```

## Usage

Load and call the custom template tag:

```django
{% load draw_menu %}

{% draw_menu "main_menu" %}
{% draw_menu "footer_menu" %}
```

Each call performs exactly one query for that menu. The hierarchy and active parent chain are then calculated entirely in memory using `parent_id` values.

## Validation rules

- A parent must belong to the same menu as its child.
- A menu item cannot be its own parent or ancestor.
- An item may use an explicit URL or a named URL, but not both.
- An item with neither URL acts as a non-clickable container and renders with `#`.

## Development

Run tests:

```bash
uv run pytest
```

Run formatting and lint checks:

```bash
uv run ruff format .
uv run ruff check .
```

Check Django configuration:

```bash
uv run python manage.py check
```
