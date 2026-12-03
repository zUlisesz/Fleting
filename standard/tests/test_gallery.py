import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import flet as ft

from StandardGallery import standard_components as gallery

from .render import render


class ValidatorTests(unittest.TestCase):
    def test_date_validator(self) -> None:
        self.assertIsNone(gallery.fecha_valida("2026-11-25"))
        self.assertEqual(gallery.fecha_valida("2026-13-40"), "Usa el formato AAAA-MM-DD")
        self.assertIsNotNone(gallery.fecha_valida("25/11/2026"))

    def test_amount_validator(self) -> None:
        self.assertIsNone(gallery.importe_valido("12,000.00"))
        self.assertIsNone(gallery.importe_valido("950.5"))
        self.assertIsNotNone(gallery.importe_valido("12.345"))


class BoardTests(unittest.TestCase):
    def render_board(self):
        page = MagicMock(theme_mode=ft.ThemeMode.LIGHT)
        dialogs = []
        with patch("flet.context", SimpleNamespace(page=page)), patch("flet.use_dialog", side_effect=dialogs.append):
            controls = render(gallery.Tablero)
        return controls, dialogs

    def test_board_renders_every_section(self) -> None:
        controls, _ = self.render_board()
        shown = [c.value for c in controls if isinstance(c, ft.Text)]

        for heading in ("Tipografía", "Botones", "Campos de texto", "Selección", "Tabla de datos", "Navegación y avisos"):
            self.assertIn(heading, shown)
        self.assertIn("Inter · Claro", shown)
        self.assertIn("Usa el formato AAAA-MM-DD", shown)

    def test_dialog_starts_closed(self) -> None:
        _, dialogs = self.render_board()

        self.assertEqual(dialogs, [None])


if __name__ == "__main__":
    unittest.main()
