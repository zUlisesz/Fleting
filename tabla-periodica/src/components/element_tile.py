"""Casilla de un elemento: color por categoría, hover, press y estado de búsqueda."""

from __future__ import annotations

from collections.abc import Callable
from enum import Enum

import flet as ft

import tokens as tk
from models import GradientSpec
from motion import anim, use_interaction

SelectHandler = Callable[[str], None]

_ALIGNMENTS: dict[str, ft.Alignment] = {
    "top_left": ft.Alignment(-1, -1),
    "top_center": ft.Alignment(0, -1),
    "top_right": ft.Alignment(1, -1),
    "center": ft.Alignment(0, 0),
    "bottom_left": ft.Alignment(-1, 1),
    "bottom_center": ft.Alignment(0, 1),
    "bottom_right": ft.Alignment(1, 1),
}


class SearchState(Enum):
    """Cómo se ve la casilla respecto a la búsqueda actual."""
    IDLE = "idle"
    MATCH = "match"
    DIM = "dim"


def build_gradient(spec: GradientSpec | None) -> ft.LinearGradient | None:
    if spec is None: return None
    return ft.LinearGradient(
        begin=_ALIGNMENTS.get(spec.begin, _ALIGNMENTS["center"]),
        end=_ALIGNMENTS.get(spec.end, _ALIGNMENTS["center"]),
        colors=[getattr(ft.Colors, name) for name in spec.colors],
    )


def tile_scale(state: SearchState, hovered: bool, pressed: bool) -> float:
    """Escala de destino: la búsqueda manda; si no, el press gana al hover."""
    if state is SearchState.MATCH:return tk.MATCH_SCALE
    if state is SearchState.DIM: return tk.DIM_SCALE
    if pressed: return tk.PRESS_SCALE
    return tk.HOVER_SCALE if hovered else 1.0

@ft.component
def EmptyCell() -> ft.Control: return ft.Container(width=tk.TILE_SIZE, height=tk.TILE_SIZE)


@ft.component
def ElementTile(
    symbol: str,
    gradient: GradientSpec | None,
    search: SearchState,
    on_select: SelectHandler,
) -> ft.Control:
    hovered, pressed, handlers = use_interaction()

    return ft.GestureDetector(
        mouse_cursor=ft.MouseCursor.CLICK,
        on_tap=lambda: on_select(symbol),
        content=ft.Container(
            content=ft.Text(symbol, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE, size=14),
            width=tk.TILE_SIZE,
            height=tk.TILE_SIZE,
            border_radius=tk.TILE_RADIUS,
            alignment=ft.Alignment(0, 0),
            gradient=build_gradient(gradient),
            bgcolor=None if gradient else ft.Colors.GREY_800,
            shadow=ft.BoxShadow(blur_radius=6, color="black45"),
            opacity=tk.DIM_OPACITY if search is SearchState.DIM else 1.0,
            scale=tile_scale(search, hovered, pressed),
            animate_opacity=anim(tk.DUR_BASE, tk.CURVE_OUT),
            animate_scale=anim(tk.DUR_PRESS if pressed else tk.DUR_FAST, tk.CURVE_SPRING),
        ),
        **handlers,
    )
