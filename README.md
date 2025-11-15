# Django Tree Menu App

Minimal Django application demonstrating a dynamic tree menu.

## Features

* Menus stored in the database.
* Editable via Django admin.
* Multiple menus per page supported.
* Active menu item determined by current URL.
* Parent items of active menu expanded.
* First level children of active item expanded.
* Menu rendering uses exactly one SQL query.
* Supports explicit URL or Django named_url.
* Implemented as a custom template tag: `{% draw_menu "menu_name" %}`.
* Uses only Django and Python standard library.

## Installation

1. Clone the repository:

```bash
git clone <repository_url>
cd tree_menu
```

2. Create and activate virtual environment:

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Configure the database in `settings.py` (PostgreSQL or SQLite).

5. Run migrations:

```bash
python manage.py migrate
```

6. Create a superuser:

```bash
python manage.py createsuperuser
```

## Environment Variables

Create a `.env` file in your project root with the following variables:

```
DB_NAME=******   # Database name
DB_USER=******   # Database user
DB_PASS=******   # Database password
DB_HOST=******   # Database host (e.g., localhost)
DB_PORT=******   # Database port (e.g., 5432 for PostgreSQL)
```

Make sure your `settings.py` reads these variables using `os.getenv`.

## Usage

1. Start the server:

```bash
python manage.py runserver
```

2. Open Django admin (`http://127.0.0.1:8000/admin/`) and create menus.

3. Add menu items (assign parent for hierarchy, set `url` or `named_url`).

4. Render menus in templates:

```django
{% load draw_menu %}
{% draw_menu "main_menu" %}
{% draw_menu "second_menu" %}
```

## Notes

* No CSS included; style menus with `<ul class="menu-level-0">`, `<ul class="menu-level-1">`, and `.menu-item`.
* Works with Django 5.2+ and Python 3.13+.
* Designed for development/testing purposes.
