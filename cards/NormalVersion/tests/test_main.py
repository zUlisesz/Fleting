"""Renderiza la vista de Cards sin abrir una ventana."""

import unittest

import flet as ft

from main import MAX_USUARIOS, USUARIOS_INICIALES, App, Toolbar, UserCard, main
from model import generate_users

from .render import render


class CardsMainTests(unittest.TestCase):
    def test_main_and_components_are_importable(self):
        for obj in (main, App, Toolbar, UserCard):
            self.assertTrue(callable(obj))

    def test_app_shows_one_card_per_initial_profile(self):
        controls = render(App)

        self.assertEqual(len([c for c in controls if isinstance(c, ft.Image)]), USUARIOS_INICIALES)

    def test_user_card_shows_name_phone_and_address(self):
        user = generate_users(1, seed=3)[0]
        shown = [c.value for c in render(UserCard, user) if isinstance(c, ft.Text)]

        self.assertEqual(shown, [user["name"], user["phone"], user["address"]])

    def test_toolbar_slider_reports_the_amount(self):
        seen = []
        controls = render(Toolbar, 3, on_cantidad=seen.append, on_regenerar=lambda: None)
        slider = next(c for c in controls if isinstance(c, ft.Slider))

        self.assertEqual(slider.max, MAX_USUARIOS)
        slider.on_change(type("E", (), {"control": type("C", (), {"value": 8.0})()})())
        self.assertEqual(seen, [8])


if __name__ == "__main__":
    unittest.main()
