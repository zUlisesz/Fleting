"""Renderiza la vista de Cards con el estándar sin abrir una ventana."""

import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import flet as ft

import Standard as stx
from main import MAX_USUARIOS, USUARIOS_INICIALES, App, Toolbar, UserCard, main
from model import generate_users

from .render import render


def render_app():
    page = MagicMock(theme_mode=ft.ThemeMode.LIGHT)
    with patch("flet.context", SimpleNamespace(page=page)):
        return render(App)


class CardsMainTests(unittest.TestCase):
    def test_app_shows_one_card_per_initial_profile(self):
        controls = render_app()

        self.assertEqual(len({id(c) for c in controls if isinstance(c, ft.Image)}), USUARIOS_INICIALES)

    def test_user_card_shows_name_phone_and_address(self):
        user = generate_users(1, seed=3)[0]
        shown = [c.value for c in render(UserCard, user) if isinstance(c, ft.Text)]

        self.assertEqual(shown, [user["name"], user["phone"], user["address"]])

    def test_user_card_uses_the_standard_mono_font_for_the_phone(self):
        user = generate_users(1, seed=3)[0]
        phone = next(c for c in render(UserCard, user) if isinstance(c, ft.Text) and c.value == user["phone"])

        self.assertEqual(phone.font_family, stx.MONO)

    def test_toolbar_slider_reports_the_amount(self):
        seen = []
        controls = render(Toolbar, 3, on_cantidad=seen.append, on_regenerar=lambda: None)
        slider = next(c for c in controls if isinstance(c, ft.Slider))

        self.assertEqual(slider.max, MAX_USUARIOS)
        slider.on_change(SimpleNamespace(control=SimpleNamespace(value=8.0)))
        self.assertEqual(seen, [8])

    def test_main_installs_the_standard_theme(self):
        page = MagicMock()
        main(page)

        self.assertIsNotNone(page.dark_theme)
        page.render.assert_called_once_with(App)


if __name__ == "__main__":
    unittest.main()
