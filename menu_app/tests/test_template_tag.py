from django.template import Context, Template
from django.test import RequestFactory, TestCase

from menu_app.models import ItemMenu, Menu


class DrawMenuTemplateTagTests(TestCase):
    def setUp(self) -> None:
        self.factory = RequestFactory()
        self.menu = Menu.objects.create(name="main_menu")

        self.catalog = ItemMenu.objects.create(
            menu=self.menu,
            name="Catalog",
            named_url="catalog",
            order=1,
        )
        self.books = ItemMenu.objects.create(
            menu=self.menu,
            parent=self.catalog,
            name="Books",
            named_url="books",
            order=1,
        )
        self.hidden_child = ItemMenu.objects.create(
            menu=self.menu,
            parent=self.books,
            name="Hidden child",
            url="/hidden/",
            order=1,
        )
        self.home = ItemMenu.objects.create(
            menu=self.menu,
            name="Home",
            named_url="home",
            order=0,
        )

    def render(self, path: str = "/") -> str:
        request = self.factory.get(path)
        template = Template('{% load draw_menu %}{% draw_menu "main_menu" %}')
        return template.render(Context({"request": request}))

    def test_renders_menu_with_exactly_one_query(self) -> None:
        with self.assertNumQueries(1):
            html = self.render("/catalog/books/")

        self.assertIn("Books", html)

    def test_uses_order_field(self) -> None:
        html = self.render("/")
        self.assertLess(html.index("Home"), html.index("Catalog"))

    def test_marks_current_item_active(self) -> None:
        html = self.render("/catalog/books/")
        self.assertIn('class="menu-item active has-children"', html)

    def test_expands_parent_chain_and_active_children(self) -> None:
        html = self.render("/catalog/books/")
        self.assertIn("Catalog", html)
        self.assertIn("Books", html)
        self.assertIn("Hidden child", html)

    def test_escapes_item_name(self) -> None:
        ItemMenu.objects.create(
            menu=self.menu,
            name='<script>alert("x")</script>',
            url="/unsafe/",
            order=99,
        )
        html = self.render("/")
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)

    def test_unknown_menu_returns_empty_string(self) -> None:
        request = self.factory.get("/")
        template = Template('{% load draw_menu %}{% draw_menu "unknown" %}')

        with self.assertNumQueries(1):
            html = template.render(Context({"request": request}))

        self.assertEqual(html, "")
