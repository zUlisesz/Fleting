"""Pruebas de la UI declarativa sin abrir una ventana."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import flet as ft

import tokens as  tk
from app import App
from components.element_tile import SearchState, tile_scale
from data import load_dataset
from render import render


def texts(controls):
    return [c.value for c in controls if isinstance(c, ft.Text)]


class TileScaleTests(unittest.TestCase):
    def test_search_wins_over_hover_and_press_wins_over_hover(self):
        self.assertEqual(tile_scale(SearchState.MATCH, True, True), tk.MATCH_SCALE)
        self.assertEqual(tile_scale(SearchState.DIM, True, False), tk.DIM_SCALE)
        self.assertEqual(tile_scale(SearchState.IDLE, True, True), tk.PRESS_SCALE)
        self.assertEqual(tile_scale(SearchState.IDLE, True, False), tk.HOVER_SCALE)
        self.assertEqual(tile_scale(SearchState.IDLE, False, False), 1.0)


class AppRenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.controls = render(App, load_dataset())

    def test_renders_title_search_and_every_symbol(self):
        values = texts(self.controls)
        self.assertIn("TABLA PERIÓDICA ELEMENTAL", values)
        self.assertIn("Selecciona un elemento", values)
        # La tabla repite La y Ac en la fila de f-block: 118 + 2 casillas con texto.
        tiles = [c for c in self.controls if isinstance(c, ft.GestureDetector)]
        self.assertEqual(len(tiles), 120)

    def test_tiles_animate_the_properties_they_derive_from_state(self):
        tile = next(c for c in self.controls if isinstance(c, ft.GestureDetector)).content
        self.assertIsNotNone(tile.animate_scale)
        self.assertIsNotNone(tile.animate_opacity)

    def test_every_interactive_property_name_exists_on_the_controls(self):
        # Un atributo mal escrito no avisa en Flet 1.0.3: se comprueba contra la API.
        field_names = {f.name for f in ft.GestureDetector.__dataclass_fields__.values()}
        for name in ("on_tap", "on_enter", "on_exit", "on_tap_down", "on_tap_up", "on_tap_cancel", "mouse_cursor"):
            self.assertIn(name, field_names)


if __name__ == "__main__":
    unittest.main()
