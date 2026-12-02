import unittest

import flet as ft

from components.animations import FadeSlideIn, HoverScale, Pulse

from .render import render


class AnimationTests(unittest.TestCase):
    def container(self, component, **kwargs) -> ft.Container:
        return render(component, ft.Text("x"), **kwargs)[0]

    def test_fade_slide_in_starts_hidden_and_animates(self) -> None:
        box = self.container(FadeSlideIn, offset=(0, 0.5))

        self.assertEqual(box.opacity, 0)
        self.assertEqual(box.offset.y, 0.5)
        self.assertIsNotNone(box.animate_opacity)
        self.assertIsNotNone(box.animate_offset)

    def test_hover_scale_starts_at_normal_size(self) -> None:
        box = self.container(HoverScale, scale=1.2)

        self.assertEqual(box.scale, 1)
        self.assertIsNotNone(box.animate_scale)
        self.assertTrue(callable(box.on_hover))

    def test_pulse_starts_at_normal_size(self) -> None:
        box = self.container(Pulse)

        self.assertEqual(box.scale, 1)
        self.assertIsNotNone(box.animate_scale)


if __name__ == "__main__":
    unittest.main()
