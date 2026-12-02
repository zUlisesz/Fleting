"""Aparición con fundido y desplazamiento al montarse."""

import asyncio

import flet as ft


@ft.component
def FadeSlideIn(
    content: ft.Control,
    *,
    duration: int = 400,
    offset: tuple[float, float] = (0, 0.15),
    curve: ft.AnimationCurve = ft.AnimationCurve.EASE_OUT,
) -> ft.Control:
    """Muestra ``content`` apareciendo desde ``offset`` (fracción de su tamaño).

    >>> FadeSlideIn(ft.Text("Hola"), offset=(-0.2, 0))   # entra desde la izquierda
    """
    visible, set_visible = ft.use_state(False)

    async def show() -> None:
        # Pausa breve: el cliente debe pintar primero el estado inicial
        # (opacity=0); si no, recibe ya el valor final y no anima.
        await asyncio.sleep(0.05)
        set_visible(True)

    ft.use_effect(show, [])

    return ft.Container(
        content=content,
        opacity=1 if visible else 0,
        offset=ft.Offset(0, 0) if visible else ft.Offset(*offset),
        animate_opacity=ft.Animation(duration, curve),
        animate_offset=ft.Animation(duration, curve),
    )
