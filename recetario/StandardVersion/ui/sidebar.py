"""Barra lateral: buscador y lista de recetas."""

from collections.abc import Callable

import flet as ft

import Standard as stx
from domain import Recipe

from .widgets import EmptyHint


def Sidebar(
    recipes: list[Recipe],
    *,
    selected_id: str | None,
    query: str,
    on_query: Callable[[str], None],
    on_select: Callable[[str], None],
    on_new: Callable[[], None],
) -> ft.Control:
    """``recipes`` ya viene filtrada por ``query``."""
    if recipes:
        items = [
            stx.ListItem(
                r.title,
                initial=r.title.strip()[:1].upper() or "?",
                index=i,
                selected=r.id == selected_id,
                on_click=lambda _, rid=r.id: on_select(rid),
                key=r.id,
            )
            for i, r in enumerate(recipes)
        ]
    else:
        items = [
            EmptyHint("No se encontraron recetas" if query.strip() else "Aún no tienes recetas registradas")
        ]

    return ft.Container(
        width=320,
        bgcolor=stx.SURFACE,
        border_radius=  14,
        padding=ft.Padding.symmetric(horizontal=18, vertical=20),
        content=ft.Column(
            expand= True,
            alignment= ft.MainAxisAlignment.START,
            spacing=16,
            controls=[
                ft.Row(
                    spacing=12,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        stx.IconBadge(ft.Icons.BOOK_ROUNDED),
                        ft.Container(stx.Display("Recetario", 22), expand=True),
                        stx.IconButton(ft.Icons.ADD_ROUNDED, "filled", on_click=lambda _: on_new(), tooltip="Nueva receta", size=44),
                    ],
                ),
                # ``stx.Input`` guarda su texto: el buscador solo cambia por lo que se teclea.
                stx.Input("Buscar recetas", query, hint="Nombre de la receta", prefix="⌕", on_change=on_query),
                stx.CodeTag("MIS RECETAS"),
                ft.Column(spacing=4, scroll=ft.ScrollMode.AUTO, expand=True, controls=items),
                stx.DarkModeSwitch("Modo oscuro"),
            ],
        ),
    )
