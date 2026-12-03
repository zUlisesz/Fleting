import dataclasses
import re
import unittest
from unittest.mock import MagicMock

import flet as ft

import Standard as stx
from Standard import tokens

HEX = re.compile(r"#[0-9A-F]{6}")


class PaletteTests(unittest.TestCase):
    def test_both_modes_define_every_color(self) -> None:
        for palette in (stx.LIGHT, stx.DARK):
            for field in dataclasses.fields(stx.Palette):
                value = getattr(palette, field.name)
                self.assertTrue(HEX.match(value), f"{field.name} = {value!r}")

    def test_light_and_dark_differ(self) -> None:
        self.assertNotEqual(stx.LIGHT.ac, stx.DARK.ac)
        self.assertNotEqual(stx.LIGHT.bg, stx.DARK.bg)

    def test_fixed_roles_carry_status_and_category_colors(self) -> None:
        scheme = tokens.color_scheme(stx.LIGHT)

        self.assertEqual(scheme.primary_fixed, stx.LIGHT.ok)
        self.assertEqual(scheme.secondary_fixed, stx.LIGHT.wa)
        self.assertEqual(scheme.tertiary_fixed, stx.LIGHT.c1)
        self.assertEqual(scheme.on_tertiary_fixed_variant, stx.LIGHT.c5)
        self.assertEqual(scheme.surface_dim, stx.LIGHT.bg)

    def test_components_use_theme_roles_not_hex(self) -> None:
        self.assertEqual(stx.ACCENT, ft.Colors.PRIMARY)
        self.assertEqual(stx.OK, ft.Colors.PRIMARY_FIXED)
        self.assertEqual(len(stx.CATEGORY), 5)

    def test_category_cycles_and_picks_text_color(self) -> None:
        self.assertEqual(stx.category(5), stx.category(0))
        self.assertEqual(stx.category(0)[1], stx.ON_CATEGORY_1)
        self.assertEqual(stx.category(3)[1], stx.ON_CATEGORY)


class ThemeTests(unittest.TestCase):
    def test_theme_builds_for_both_modes(self) -> None:
        for palette in (stx.LIGHT, stx.DARK):
            theme = stx.build_theme(palette)
            self.assertEqual(theme.font_family, stx.SANS)
            self.assertEqual(theme.scaffold_bgcolor, palette.bg)
            self.assertEqual(theme.slider_theme.thumb_color, palette.thumb)

    def test_setup_page_installs_both_themes(self) -> None:
        page = MagicMock()

        stx.setup_page(page, "Prueba", dark=True)

        self.assertEqual(page.title, "Prueba")
        self.assertIs(page.fonts, stx.FONTS)
        self.assertEqual(page.theme.color_scheme.primary, stx.LIGHT.ac)
        self.assertEqual(page.dark_theme.color_scheme.primary, stx.DARK.ac)
        self.assertEqual(page.theme_mode, ft.ThemeMode.DARK)

    def test_set_dark_switches_mode_and_updates(self) -> None:
        page = MagicMock()

        stx.set_dark(page, False)

        self.assertEqual(page.theme_mode, ft.ThemeMode.LIGHT)
        page.update.assert_called_once()

    def test_shadow_levels(self) -> None:
        self.assertEqual(stx.shadow(0), [])
        self.assertEqual(len(stx.shadow(2)), 2)
        self.assertEqual(stx.shadow(3)[0].color, stx.SHADOW_DEEP)
        self.assertTrue(stx.glow(stx.ERROR)[1].color.startswith(stx.ERROR))


if __name__ == "__main__":
    unittest.main()
