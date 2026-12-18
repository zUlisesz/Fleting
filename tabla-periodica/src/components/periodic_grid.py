"""Rejilla de la tabla periódica."""

from __future__ import annotations

import flet as ft
import tokens as tk
from components.element_tile import ElementTile, EmptyCell, SearchState, SelectHandler
from models import GradientSpec, Table, Element


def search_state(symbol: str, matches: frozenset[str] | None) -> SearchState:
    if matches is None: return SearchState.IDLE
    return SearchState.MATCH if symbol in matches else SearchState.DIM

@ft.component
def PeriodicGrid(
    table: Table,
    elements: dict[str, Element],
    gradients: dict[str, GradientSpec],
    matches: frozenset[str] | None,
    on_select: SelectHandler,
) -> ft.Control:
    rows: list[ft.Control] = []
    for r, row in enumerate(table):
        cells: list[ft.Control] = []
        for c, symbol in enumerate(row):
            key = f"{r}-{c}"
            if symbol is None:
                cells.append(EmptyCell(key=key))
                continue
            element = elements.get(symbol)
            cells.append(
                ElementTile(
                    symbol=symbol,
                    gradient=gradients.get(element.category) if element else None,
                    search=search_state(symbol, matches),
                    on_select=on_select,
                    key=key,
                )
            )
        rows.append(
            ft.Row(
                controls= cells, 
                alignment=ft.MainAxisAlignment.CENTER, 
                spacing=tk.TILE_SPACING, 
                key=str(r)
            )
        )
    return ft.Column( controls = rows, spacing=tk.TILE_SPACING)
