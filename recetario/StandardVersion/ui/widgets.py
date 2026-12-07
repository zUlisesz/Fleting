"""Piezas visuales pequeñas y reutilizables, con el Estándar UI."""

from collections.abc import Callable
from dataclasses import dataclass

import flet as ft

import Standard as stx


@dataclass(frozen=True, eq=False)
class Notice:
    """Mensaje breve (snackbar). ``eq=False``: cada aviso es distinto aunque repita el texto."""

    text: str
    error: bool = False


@ft.component
def Toast(notice: Notice, *, on_dismiss: Callable[[], None]) -> ft.Control:
    """Muestra el aviso mientras el componente esté montado."""
    ft.use_dialog(
        ft.SnackBar(
            content=ft.Row(
                [
                    ft.Icon(
                        ft.Icons.ERROR_OUTLINE if notice.error else ft.Icons.CHECK_ROUNDED,
                        size=18,
                        color=stx.ON_ERROR if notice.error else stx.INVERSE_ACCENT,
                    ),
                    stx.Text(notice.text, 14, stx.ON_ERROR if notice.error else stx.ON_INVERSE, stx.W.W_500),
                ],
                spacing=12,
            ),
            bgcolor=stx.ERROR if notice.error else None,
            duration=3000,
            width=420,
            on_dismiss=lambda _: on_dismiss(),
        )
    )
    return ft.Container(visible=False)


def EmptyHint(text: str) -> ft.Control:
    return ft.Container(
        stx.Text(text, 13, stx.MUTED, text_align=ft.TextAlign.CENTER),
        padding=16,
        alignment=ft.Alignment.CENTER,
    )


def SectionCard(
    title: str,
    *,
    icon: ft.IconData,
    kind: str,
    count: int,
    action_label: str,
    on_action: Callable[[], None],
    spacing: int,
    children: list[ft.Control],
) -> ft.Control:
    """Tarjeta con encabezado (icono, título, contador, botón de acción) y contenido."""
    header = ft.Row(
        spacing=12,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            stx.IconBadge(icon, kind, 40),
            stx.Display(title, 19),
            stx.Badge(str(count), "neutral", dot=False),
            ft.Container(expand=True),
            stx.Button(action_label, "tonal", on_click=lambda _: on_action(), icon=ft.Icons.ADD, height=40),
        ],
    )
    return stx.Card([header, ft.Column(spacing=spacing, controls=children)], spacing=16)
