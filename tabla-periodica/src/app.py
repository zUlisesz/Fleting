"""Componente raíz: estado de búsqueda y selección, y composición de la pantalla."""
from __future__ import annotations

import flet as ft

from components.analyzer import Analyzer
from components.detail_card import DetailCard
from components.periodic_grid import PeriodicGrid
from materials import build_detail, matching_symbols
from models import Dataset

@ft.component
def App(dataset: Dataset) -> ft.Control:
    selected, set_selected = ft.use_state(None)  # str | None
    query, set_query = ft.use_state("")

    matches = ft.use_memo(lambda: matching_symbols(dataset.elements, query), [query])
    element = dataset.elements.get(selected) if selected else None

    return ft.Column(
        controls=[
            ft.Text(
                value = "TABLA PERIÓDICA ELEMENTAL", 
                size=36, 
                weight=ft.FontWeight.BOLD, 
                color=ft.Colors.BLUE_200
            ),
            ft.TextField(
                label="Buscar elemento...",
                value=query,
                on_change=lambda e: set_query(e.control.value or ""),
                width=400,
                prefix_icon=ft.Icons.SEARCH,
                border_radius=10,
                bgcolor=ft.Colors.GREY_900,
            ),
            ft.Row(
                controls=[
                    DetailCard(detail=build_detail(element) if element else None, symbol=selected),
                    Analyzer(elements=dataset.elements),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=20,
            ),
            ft.Divider(height=20, color="transparent"),
            PeriodicGrid(
                table=dataset.table,
                elements=dataset.elements,
                gradients=dataset.gradients,
                matches=matches,
                on_select=set_selected,
            ),
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=15,
    )
