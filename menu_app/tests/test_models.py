from django.core.exceptions import ValidationError
from django.test import TestCase

from menu_app.models import ItemMenu, Menu


class ItemMenuModelTests(TestCase):
    def setUp(self) -> None:
        self.menu = Menu.objects.create(name="main_menu")
        self.other_menu = Menu.objects.create(name="footer_menu")

    def test_rejects_url_and_named_url_together(self) -> None:
        item = ItemMenu(
            menu=self.menu,
            name="Invalid",
            url="/invalid/",
            named_url="home",
        )

        with self.assertRaises(ValidationError):
            item.full_clean()

    def test_rejects_parent_from_another_menu(self) -> None:
        parent = ItemMenu.objects.create(menu=self.other_menu, name="Other parent")
        item = ItemMenu(menu=self.menu, name="Child", parent=parent)

        with self.assertRaises(ValidationError):
            item.full_clean()

    def test_returns_hash_for_unknown_named_url(self) -> None:
        item = ItemMenu(menu=self.menu, name="Missing", named_url="missing-view")
        self.assertEqual(item.get_url(), "#")
