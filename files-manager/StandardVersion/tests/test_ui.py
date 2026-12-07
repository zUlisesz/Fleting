"""Renderiza la versión Standard del gestor de archivos sin abrir una ventana."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import flet as ft

from main import App, Listing, main, read_listing, status_text
from shell import Shell
from ui import ConfirmDeleteDialog, EntryRow, NameDialog, Notice, SearchBar, Toast

from .render import render


def texts(controls) -> list[str]:
    return [c.value for c in controls if isinstance(c, ft.Text) and isinstance(c.value, str)]


def render_app(component=App, *args, **kwargs):
    """Renderiza con la página y los diálogos simulados; devuelve (controles, diálogos abiertos)."""
    page = MagicMock(theme_mode=ft.ThemeMode.LIGHT)
    dialogs = []
    with patch("flet.context", SimpleNamespace(page=page)), patch("flet.use_dialog", side_effect=dialogs.append):
        return render(component, *args, **kwargs), dialogs


class ListingTests(unittest.TestCase):
    def test_read_listing_applies_the_search_only_to_the_current_folder(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "a.txt").write_text("x")
            (base / "sub").mkdir()
            (base / "sub" / "a-dentro.txt").write_text("x")

            listing = read_listing(Shell(base), "a")

            self.assertEqual([p.name for p in listing.entries], ["a.txt"])
            self.assertEqual(listing.total, 2)

    def test_status_text(self):
        entries = [Path("a")]
        self.assertEqual(status_text(Listing(entries, 1), ""), "1 elemento")
        self.assertEqual(status_text(Listing(entries * 2, 2), ""), "2 elementos")
        self.assertEqual(status_text(Listing(entries, 4), " a "), "1 de 4 elementos coinciden con «a»")
        self.assertEqual(status_text(Listing([], 0, "boom"), ""), "Error al cargar el contenido.")


class AppRenderTests(unittest.TestCase):
    def test_app_lists_the_entries_of_the_start_folder(self):
        with TemporaryDirectory() as tmp:
            (Path(tmp) / "uno.txt").write_text("x")
            (Path(tmp) / "carpeta").mkdir()

            with patch("main.Shell", lambda: Shell(tmp)):
                controls, _ = render_app()

            names = texts(controls)
            self.assertIn("uno.txt", names)
            self.assertIn("carpeta", names)
            self.assertTrue(any(isinstance(c, ft.TextField) for c in controls))

    def test_empty_folder_shows_a_message(self):
        with TemporaryDirectory() as tmp, patch("main.Shell", lambda: Shell(tmp)):
            controls, _ = render_app()

        self.assertIn("Esta carpeta está vacía.", texts(controls))

    def test_start_folder_cannot_go_up(self):
        with TemporaryDirectory() as tmp, patch("main.Shell", lambda: Shell(tmp)):
            controls, _ = render_app()

        up = next(c for c in controls if isinstance(c, ft.IconButton) and c.tooltip == "Subir un nivel")
        self.assertIsNone(up.on_click)

    def test_entry_row_disables_opening_for_files(self):
        with TemporaryDirectory() as tmp:
            file = Path(tmp) / "a.txt"
            file.write_text("x")
            folder = Path(tmp) / "d"
            folder.mkdir()
            file_open = next(c for c in render(EntryRow, file, on_open=print, on_rename=print, on_delete=print)
                             if isinstance(c, ft.IconButton) and c.tooltip == "No es una carpeta")
            folder_open = next(c for c in render(EntryRow, folder, on_open=print, on_rename=print, on_delete=print)
                               if isinstance(c, ft.IconButton) and c.tooltip == "Abrir carpeta")

        self.assertIsNone(file_open.on_click)
        self.assertIsNotNone(folder_open.on_click)

    def test_main_is_callable(self):
        self.assertTrue(callable(main))


class SearchBarTests(unittest.TestCase):
    def test_clear_button_only_appears_with_a_query(self):
        def clear_buttons(query):
            controls, _ = render_app(SearchBar, query, on_change=print, on_new_folder=print, on_clear=print)
            found = {id(c) for c in controls if isinstance(c, ft.IconButton) and c.tooltip == "Limpiar búsqueda"}
            return list(found)  # render puede visitar un control dos veces

        self.assertEqual(clear_buttons(""), [])
        self.assertEqual(len(clear_buttons("a")), 1)


class DialogTests(unittest.TestCase):
    def test_name_dialog_opens_a_field_with_the_initial_value(self):
        _, dialogs = render_app(NameDialog, "Renombrar", label="Nuevo nombre", confirm_label="Guardar",
                                initial="a.txt", on_submit=print, on_close=print)

        field = next(c for c in _walk_dialog(dialogs[-1]) if isinstance(c, ft.TextField))
        self.assertEqual(field.value, "a.txt")
        self.assertIsNone(field.error)

    def test_confirm_delete_dialog_names_the_item(self):
        _, dialogs = render_app(ConfirmDeleteDialog, "a.txt", on_confirm=print, on_close=print)

        self.assertIn("a.txt. La acción no se puede deshacer.", texts(_walk_dialog(dialogs[-1])))

    def test_toast_uses_the_error_color_for_errors(self):
        _, ok = render_app(Toast, Notice("Listo"), on_dismiss=print)
        _, bad = render_app(Toast, Notice("Falló", error=True), on_dismiss=print)

        self.assertIsNone(ok[-1].bgcolor)
        self.assertEqual(bad[-1].bgcolor, ft.Colors.ERROR)


def _walk_dialog(dialog):
    from .render import walk
    return list(walk(dialog))


if __name__ == "__main__":
    unittest.main()
