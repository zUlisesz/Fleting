import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import flet as ft

import Standard as stx

from .render import render


def texts(controls) -> list[str]:
    return [c.value for c in controls if isinstance(c, ft.Text) and isinstance(c.value, str)]


def unique(controls) -> list:
    """El recorrido de ``render`` puede pasar dos veces por el mismo control."""
    return list({id(c): c for c in controls}.values())


def event(value) -> SimpleNamespace:
    return SimpleNamespace(control=SimpleNamespace(value=value))


class ButtonTests(unittest.TestCase):
    def test_variants_wrap_the_matching_native_button(self) -> None:
        natives = {
            "primary": ft.FilledButton,
            "tonal": ft.FilledTonalButton,
            "elevated": ft.Button,
            "secondary": ft.OutlinedButton,
            "ghost": ft.TextButton,
            "danger": ft.FilledButton,
        }
        for variant, native in natives.items():
            self.assertIs(type(stx.Button("x", variant).content), native, variant)

    def test_primary_and_danger_glow_with_their_color(self) -> None:
        self.assertTrue(stx.Button("x").shadow[1].color.startswith(stx.ACCENT))
        self.assertTrue(stx.Button("x", "danger").shadow[1].color.startswith(stx.ERROR))
        self.assertEqual(stx.Button("x", "ghost").shadow, [])

    def test_disabled_button_loses_its_glow(self) -> None:
        button = stx.Button("x", disabled=True)

        self.assertTrue(button.content.disabled)
        self.assertEqual(button.shadow, [])


class VisualTests(unittest.TestCase):
    def test_card_shows_heading_and_tag(self) -> None:
        card = stx.Card(ft.Text("cuerpo"), heading="Botones", tag="ft.Button", col={"md": 4})

        self.assertEqual(card.col, {"md": 4})
        self.assertEqual(texts(card.content.controls[0].controls[:1]), ["Botones"])
        self.assertEqual(card.content.controls[0].controls[1].content.value, "ft.Button")

    def test_badge_uses_the_soft_and_strong_color_of_its_kind(self) -> None:
        badge = stx.Badge("Sin stock", "error")

        self.assertEqual(badge.bgcolor, stx.ERROR_SOFT)
        self.assertEqual(badge.content.controls[1].color, stx.ERROR)

    def test_hero_stat_card_uses_the_hero_role(self) -> None:
        self.assertEqual(stx.StatCard("Valor", "$1", "hero").bgcolor, stx.HERO)
        self.assertEqual(stx.StatCard("Faltan", "9", "error").content.controls[1].color, stx.ERROR)

    def test_data_table_builds_rows_and_marks_the_selected_one(self) -> None:
        picked = []
        table = stx.DataTable(
            [stx.TableColumn("codigo", "Código", mono=True), stx.TableColumn("n", numeric=True)],
            [{"codigo": "TRP-1", "n": 3}, {"codigo": "TRP-2", "n": 0}],
            selected=1,
            on_select=picked.append,
        )

        self.assertEqual([r.selected for r in table.rows], [False, True])
        self.assertEqual(table.rows[0].cells[0].content.font_family, stx.MONO)
        self.assertTrue(table.columns[1].numeric)
        table.rows[0].on_select_change(None)
        self.assertEqual(picked, [0])

    def test_nav_rail_reports_the_key_of_the_picked_item(self) -> None:
        picked = []
        items = [stx.NavItem("a", "A", ft.Icons.HOME), stx.NavItem("b", "B", ft.Icons.MENU)]
        rail = stx.NavRail(items, "b", picked.append)

        self.assertEqual(rail.selected_index, 1)
        rail.on_change(SimpleNamespace(control=SimpleNamespace(selected_index=0)))
        self.assertEqual(picked, ["a"])

    def test_show_toast_opens_a_snackbar(self) -> None:
        page = MagicMock()

        bar = stx.show_toast(page, "Guardado", "Deshacer")

        page.show_dialog.assert_called_once_with(bar)
        self.assertEqual(bar.action, "Deshacer")

    def test_modal_puts_the_actions_in_its_body(self) -> None:
        dialog = stx.Modal("¿Eliminar?", "No se puede deshacer.", [stx.Button("Eliminar", "danger")])

        self.assertIsInstance(dialog, ft.AlertDialog)
        self.assertIn("¿Eliminar?", texts(render(lambda: dialog.content)))


class InputTests(unittest.TestCase):
    def field(self, controls) -> ft.TextField:
        return next(c for c in controls if isinstance(c, ft.TextField))

    def test_invalid_value_shows_the_error_and_tints_the_field(self) -> None:
        controls = render(stx.Input, "Fecha", "2026-13-40", validate=lambda v: "Usa el formato AAAA-MM-DD")

        self.assertIn("Usa el formato AAAA-MM-DD", texts(controls))
        self.assertEqual(self.field(controls).fill_color, stx.ERROR_SOFT)

    def test_valid_value_shows_the_helper(self) -> None:
        controls = render(stx.Input, "Importe", "12.00", helper="Máximo dos decimales", validate=lambda v: None)

        self.assertIn("Máximo dos decimales", texts(controls))
        self.assertEqual(self.field(controls).fill_color, stx.SURFACE_2)

    def test_typing_reports_the_new_value(self) -> None:
        seen = []
        field = self.field(render(stx.Input, "Concepto", on_change=seen.append))

        field.on_change(event("Pago"))

        self.assertEqual(seen, ["Pago"])

    def test_prefix_is_rendered_in_mono(self) -> None:
        field = self.field(render(stx.Input, "Importe", "1", prefix="$"))

        self.assertEqual(field.prefix.font_family, stx.MONO)


class StatefulTests(unittest.TestCase):
    def test_select_lists_the_options(self) -> None:
        dropdown = next(c for c in render(stx.Select, "Depto", ["A", stx.Option("b", "B")], "A")
                        if isinstance(c, ft.Dropdown))

        self.assertEqual([o.key for o in dropdown.options], ["A", "b"])
        self.assertEqual(dropdown.value, "A")

    def test_segmented_marks_the_current_option_and_reports_clicks(self) -> None:
        seen = []
        controls = render(stx.Segmented, ["Todos", "Gastos"], "Gastos", on_change=seen.append)
        segments = [c for c in unique(controls) if isinstance(c, ft.Container) and c.key in ("Todos", "Gastos")]

        self.assertEqual([s.bgcolor for s in segments], [None, stx.SURFACE])
        segments[0].on_click(None)
        self.assertEqual(seen, ["Todos"])

    def test_chip_group_toggles_keys(self) -> None:
        seen = []
        chips = [c for c in unique(render(stx.ChipGroup, ["A", "B"], ["A"], on_change=seen.append))
                 if isinstance(c, ft.Chip)]

        self.assertEqual([c.selected for c in chips], [True, False])
        chips[1].on_select(None)
        self.assertEqual(seen, [["A", "B"]])

    def test_switch_and_slider_report_values(self) -> None:
        seen = []
        switch = next(c for c in render(stx.Switch, "Avisos", False, seen.append) if isinstance(c, ft.Switch))
        slider = next(c for c in render(stx.Slider, "Stock", 40, on_change=seen.append) if isinstance(c, ft.Slider))

        switch.on_change(event(True))
        slider.on_change(event(55))

        self.assertEqual(seen, [True, 55.0])

    def test_dark_mode_switch_changes_the_page_theme(self) -> None:
        page = MagicMock(theme_mode=ft.ThemeMode.LIGHT)
        with patch("flet.context", SimpleNamespace(page=page)):
            switch = next(c for c in render(stx.DarkModeSwitch) if isinstance(c, ft.Switch))
            self.assertFalse(switch.value)
            switch.on_change(event(True))

        self.assertEqual(page.theme_mode, ft.ThemeMode.DARK)
        page.update.assert_called_once()


if __name__ == "__main__":
    unittest.main()
