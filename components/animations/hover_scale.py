"""Escala suave del contenido al pasar el cursor."""

import flet as ft


@ft.component
def HoverScale(
    content: ft.Control,
    *,
    scale: float = 1.05,
    duration: int = 150,
) -> ft.Control:
    """Agranda ``content`` a ``scale`` mientras el cursor está encima.

    >>> HoverScale(Button("Enviar"), scale=1.1)
    """
    hovered, set_hovered = ft.use_state(False)

    return ft.Container(
        content=content,
        scale=scale if hovered else 1,
        animate_scale=ft.Animation(duration, ft.AnimationCurve.EASE_OUT),
        on_hover=lambda e: set_hovered(str(e.data).lower() == "true"),
    )
