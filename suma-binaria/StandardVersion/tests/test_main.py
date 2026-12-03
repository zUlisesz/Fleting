"""Renderiza los componentes sin abrir una ventana."""

import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import flet as ft

import Standard as stx
from binario import sumar
from main import (
    MAX_CELL,
    MIN_CELL,
    AdditionSheet,
    App,
    Equivalence,
    cell_size,
    main,
    strip_zeros,
    validar_binario,
)

from .render import render


def texts(controls) -> list[str]:
    return [c.value for c in controls if isinstance(c, ft.Text) and isinstance(c.value, str)]


def render_app():
    page = MagicMock(theme_mode=ft.ThemeMode.LIGHT)
    with patch("flet.context", SimpleNamespace(page=page)):
        return render(App)


class HelpersTests(unittest.TestCase):
    def test_strip_zeros_keeps_at_least_one_digit(self):
        self.assertEqual(strip_zeros("0010"), "10")
        self.assertEqual(strip_zeros("000"), "0")
        self.assertEqual(strip_zeros("1"), "1")

    def test_cells_shrink_with_the_number_of_columns_within_limits(self):
        self.assertEqual(cell_size(3), MAX_CELL)
        self.assertLess(cell_size(17), cell_size(8))
        self.assertGreaterEqual(cell_size(500), MIN_CELL)

    def test_validator_accepts_empty_and_binary_and_rejects_the_rest(self):
        self.assertIsNone(validar_binario(""))
        self.assertIsNone(validar_binario("1011"))
        self.assertEqual(validar_binario("102"), "Escribe solo ceros y unos.")
        self.assertIn("Máximo", validar_binario("1" * 17))


class AppTests(unittest.TestCase):
    def test_initial_screen_asks_for_two_numbers_and_the_clear_button_is_disabled(self):
        controls = render_app()

        self.assertIn("Escribe dos números binarios y el resultado aparece aquí.", texts(controls))
        labels = [c.value for c in controls if isinstance(c, ft.Text)]
        self.assertIn("Primer número", labels)
        self.assertIn("Segundo número", labels)
        clear = next(c for c in controls if isinstance(c, ft.FilledButton) or isinstance(c, ft.OutlinedButton))
        self.assertTrue(clear.disabled)

    def test_main_installs_the_standard_theme(self):
        page = MagicMock()
        main(page)

        self.assertIsNotNone(page.theme)
        self.assertIsNotNone(page.dark_theme)
        page.render.assert_called_once_with(App)


class ComponentTests(unittest.TestCase):
    def test_addition_sheet_draws_operands_and_result(self):
        controls = render(AdditionSheet, sumar("101", "11"))

        shown = texts(controls)
        self.assertEqual(shown.count("+"), 1)
        # acarreos (tres 1) + 101 + 11 + resultado 1000, en el orden en que se dibujan
        self.assertEqual("".join(t for t in shown if t in ("0", "1")), "111" + "101" + "11" + "1000")
        self.assertIn("Acarreos", shown)

    def test_filled_bits_use_the_accent_role(self):
        controls = render(AdditionSheet, sumar("1", "1"))

        self.assertIn(stx.ACCENT, [c.bgcolor for c in controls if isinstance(c, ft.Container)])

    def test_equivalence_shows_the_decimal_operation(self):
        self.assertIn("5 + 3 = 8", texts(render(Equivalence, sumar("101", "11"))))


if __name__ == "__main__":
    unittest.main()
