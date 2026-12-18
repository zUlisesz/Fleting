"""Tarjeta con las propiedades del elemento seleccionado."""

from __future__ import annotations

import flet as ft

import tokens as tk
from models import Detail
from motion import ms

_INNER_WIDTH = tk.CARD_WIDTH - 2 * tk.CARD_PADDING
_INNER_HEIGHT = tk.CARD_HEIGHT - 2 * tk.CARD_PADDING

PLACEHOLDER = Detail(
    title="Selecciona un elemento",
    info="Haz clic en un elemento para ver sus propiedades",
    chemistry="",
)

def _content(detail: Detail, key: str) -> ft.Control:
    # ``key`` distinta por elemento: así el AnimatedSwitcher hace la transición.
    return ft.Container(
        key=key,
        width=_INNER_WIDTH,
        height=_INNER_HEIGHT,
        content=ft.Column(
            controls= [
                ft.Text(detail.title, size=30, weight=ft.FontWeight.BOLD),
                ft.Text(detail.info, size=16, text_align=ft.TextAlign.CENTER),
                ft.Divider(color=ft.Colors.WHITE_24),
                ft.Text(
                    detail.chemistry,
                    size=14,
                    text_align=ft.TextAlign.CENTER,
                    color=ft.Colors.WHITE_70,
                    selectable=True,
                ),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,
        ),
    )


@ft.component
def DetailCard(detail: Detail | None, symbol: str | None) -> ft.Control:
    shown = detail or PLACEHOLDER
    return ft.Container(
        width=tk.CARD_WIDTH,
        height=tk.CARD_HEIGHT,
        bgcolor=ft.Colors.BLUE_ACCENT,
        border_radius=tk.CARD_RADIUS,
        padding=tk.CARD_PADDING,
        shadow=ft.BoxShadow(blur_radius=10, color=ft.Colors.BLACK_45),
        content=ft.AnimatedSwitcher(
            _content(shown, key=symbol or "placeholder"),
            transition=ft.AnimatedSwitcherTransition.SCALE,
            duration=ms(tk.DUR_ENTER),
            reverse_duration=ms(tk.DUR_FAST),
            switch_in_curve=tk.CURVE_SPRING,
            switch_out_curve=ft.AnimationCurve.EASE_IN_CUBIC,
        ),
    )
