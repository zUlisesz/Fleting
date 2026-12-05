"""Renderiza la versión Standard del organizador sin abrir una ventana."""

import os
import unittest
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import flet as ft

import Standard as stx
from main import MENSAJE_TITULO, VACIO, App, TareaFila, main, titulo_invalido
from modelo import Repositorio, Tarea, ruta_por_defecto

from .render import render


def texts(controls) -> list[str]:
    """Textos visibles, incluidas las etiquetas de las casillas."""
    shown = [c.value for c in controls if isinstance(c, ft.Text) and isinstance(c.value, str)]
    return shown + [c.label for c in controls if isinstance(c, ft.Checkbox) and isinstance(c.label, str)]


class OrganizadorTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ, {"FLET_CURSO_DATA_DIR": tmp.name})
        env.start()
        self.addCleanup(env.stop)

    def render_app(self):
        page = MagicMock(theme_mode=ft.ThemeMode.LIGHT)
        dialogs = []
        with patch("flet.context", SimpleNamespace(page=page)), patch("flet.use_dialog", side_effect=dialogs.append):
            return render(App), dialogs

    def test_empty_app_invites_to_add_the_first_task(self):
        controls, dialogs = self.render_app()
        shown = texts(controls)

        self.assertIn("Agrega tu primera tarea para comenzar.", shown)
        self.assertIn(VACIO, shown)
        self.assertIn("Captura / edición", shown)
        self.assertEqual(dialogs, [None])

    def test_saved_tasks_show_up_with_their_priority_and_the_totals(self):
        repo = Repositorio(ruta_por_defecto())
        repo.agregar("Preparar exposición", "Alta")
        hecha = repo.agregar("Leer capítulo", "Media")
        repo.completar(hecha, True)

        shown = texts(self.render_app()[0])

        self.assertIn("Preparar exposición", shown)
        self.assertIn("Leer capítulo", shown)
        self.assertIn("Alta", shown)
        self.assertEqual(shown[shown.index("Total") + 1], "2")
        self.assertEqual(shown[shown.index("Completadas") + 1], "1")
        self.assertIn("1 / 2", shown)
        self.assertNotIn(VACIO, shown)

    def test_saving_an_empty_title_does_not_write_anything(self):
        controls, _ = self.render_app()
        next(c for c in controls if isinstance(c, ft.FilledButton)).on_click(None)

        self.assertEqual(Repositorio(ruta_por_defecto()).listar(), [])

    def test_unreadable_storage_shows_the_reason(self):
        with patch("main.Repositorio", side_effect=OSError("sin permisos")):
            shown = texts(self.render_app()[0])

        self.assertIn("No se pudo abrir el almacenamiento: sin permisos", shown)

    def test_new_task_button_is_the_primary_action(self):
        controls, _ = self.render_app()

        self.assertTrue(any(isinstance(c, ft.FilledButton) and c.content == "Agregar tarea" for c in controls))


class ComponentTests(unittest.TestCase):
    def test_title_validation_matches_the_model_rules(self):
        self.assertTrue(titulo_invalido("   "))
        self.assertTrue(titulo_invalido("x" * 81))
        self.assertFalse(titulo_invalido(" Estudiar "))
        self.assertEqual(MENSAJE_TITULO, "Escribe entre 1 y 80 caracteres.")

    def test_task_row_reports_each_action_with_its_task(self):
        tarea = Tarea(7, "Leer", "Baja", False)
        seen = []
        controls = render(
            TareaFila,
            tarea,
            on_completar=lambda t, v: seen.append(("completar", t.id, v)),
            on_editar=lambda t: seen.append(("editar", t.id)),
            on_eliminar=lambda t: seen.append(("eliminar", t.id)),
        )
        buttons = [c for c in controls if isinstance(c, ft.IconButton)]

        for button in buttons:
            button.on_click(None)
        next(c for c in controls if isinstance(c, ft.Checkbox)).on_change(SimpleNamespace(control=SimpleNamespace(value=True)))

        self.assertEqual(seen, [("editar", 7), ("eliminar", 7), ("completar", 7, True)])

    def test_priority_badge_uses_the_matching_kind(self):
        shown = {t: render(TareaFila, Tarea(1, "x", t, False), on_completar=None, on_editar=None, on_eliminar=None)
                 for t in ("Alta", "Baja")}

        def badge(controls):
            return next(c for c in controls if isinstance(c, ft.Container) and c.bgcolor in (stx.ERROR_SOFT, stx.OK_SOFT))

        self.assertEqual(badge(shown["Alta"]).bgcolor, stx.ERROR_SOFT)
        self.assertEqual(badge(shown["Baja"]).bgcolor, stx.OK_SOFT)

    def test_main_installs_the_standard_theme(self):
        page = MagicMock()
        main(page)

        self.assertIsNotNone(page.dark_theme)
        page.render.assert_called_once_with(App)


if __name__ == "__main__":
    unittest.main()
