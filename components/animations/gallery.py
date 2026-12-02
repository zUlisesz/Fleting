"""Galería que presenta todas las animaciones reutilizables."""

import flet as ft

from ..atoms import Button
from ..gallery._layout import sample_grid
from .fade_slide_in import FadeSlideIn
from .hover_scale import HoverScale
from .pulse import Pulse


def _box(text: str, color: str) -> ft.Control:
    return ft.Container(
        content=ft.Text(text, color=ft.Colors.WHITE, weight=ft.FontWeight.W_600),
        bgcolor=color,
        padding=ft.Padding.symmetric(horizontal=20, vertical=14),
        border_radius=12,
    )


@ft.component
def AnimationsGallery() -> ft.Control:
    """Ejemplos de ``FadeSlideIn``, ``HoverScale`` y ``Pulse``.

    El botón «Replay» cambia el ``key`` de las animaciones de entrada: Flet las
    desmonta y vuelve a montar, así que se reproducen otra vez.
    """
    run, set_run = ft.use_state(0)

    samples = [
        (
            "FadeSlideIn · desde abajo",
            "offset=(0, 0.3)",
            FadeSlideIn(_box("Hola", "#2563EB"), offset=(0, 0.3), key=f"up{run}"),
        ),
        (
            "FadeSlideIn · desde la izquierda",
            "offset=(-0.5, 0), duration=700",
            FadeSlideIn(
                _box("Hola", "#16A34A"), offset=(-0.5, 0), duration=700, key=f"left{run}"
            ),
        ),
        (
            "FadeSlideIn · rebote",
            "curve=BOUNCE_OUT",
            FadeSlideIn(
                _box("Hola", "#DB2777"),
                offset=(0, -0.8),
                duration=900,
                curve=ft.AnimationCurve.BOUNCE_OUT,
                key=f"bounce{run}",
            ),
        ),
        (
            "HoverScale",
            "Pasa el cursor (scale=1.1)",
            HoverScale(_box("Hover", "#9333EA"), scale=1.1),
        ),
        (
            "HoverScale · botón",
            "Envuelve cualquier componente",
            HoverScale(Button("Enviar", icon=ft.Icons.SEND), scale=1.15),
        ),
        (
            "Pulse · icono",
            "period=800",
            Pulse(ft.Icon(ft.Icons.NOTIFICATIONS, color="#DC2626", size=40)),
        ),
        (
            "Pulse · intenso y lento",
            "scale=1.3, period=1500",
            Pulse(_box("Nuevo", "#F59E0B"), scale=1.3, period=1500),
        ),
    ]

    return ft.Column(
        spacing=16,
        controls=[
            Button("Replay", icon=ft.Icons.REPLAY, on_click=lambda _: set_run(run + 1)),
            sample_grid(samples, height=170),
        ],
    )
