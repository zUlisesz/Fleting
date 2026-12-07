"""Panel derecho: detalle de la receta seleccionada."""

from collections.abc import Callable

import flet as ft

import Standard as stx
from domain import IngredientLine, Instruction, RecipeDetail

from .widgets import EmptyHint, SectionCard


def NoSelection(*, on_create: Callable[[], None]) -> ft.Control:
    return ft.Container(
        expand=True,
        alignment=ft.Alignment.CENTER,
        content=ft.Column(
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=16,
            controls=[
                stx.IconBadge(ft.Icons.RESTAURANT_MENU, "neutral", 72),
                stx.Display("Selecciona o crea una receta", 20, stx.MUTED),
                stx.Button("Crear primera receta", "primary", on_click=lambda _: on_create(), icon=ft.Icons.ADD),
            ],
        ),
    )


def ErrorMessage(message: str, *, on_retry: Callable[[], None]) -> ft.Control:
    """Pantalla de error con opción de reintentar (p. ej. MySQL no disponible)."""
    return ft.Container(
        expand=True,
        alignment=ft.Alignment.CENTER,
        content=ft.Column(
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=16,
            controls=[
                stx.IconBadge(ft.Icons.ERROR_OUTLINE, "error", 64),
                stx.Text(message, 15, stx.ERROR, text_align=ft.TextAlign.CENTER),
                stx.Button("Reintentar", "primary", on_click=lambda _: on_retry(), icon=ft.Icons.REFRESH),
            ],
        ),
    )


def RecipeHeader(detail: RecipeDetail, *, on_edit: Callable[[], None], on_delete: Callable[[], None]) -> ft.Control:
    return ft.Row(
        spacing=14,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            stx.IconBadge(ft.Icons.DINNER_DINING, "accent", 52),
            ft.Column(
                spacing=2,
                tight=True,
                expand=True,
                controls=[
                    stx.Display(detail.title, 26),
                    stx.Mono(f"ID: {detail.id[:8]}...", 11),
                ],
            ),
            stx.IconButton(ft.Icons.EDIT_OUTLINED, "tonal", on_click=lambda _: on_edit(), tooltip="Editar título", size=44),
            stx.IconButton(ft.Icons.DELETE_OUTLINE_ROUNDED, "plain", on_click=lambda _: on_delete(), tooltip="Eliminar receta", size=44),
        ],
    )


def _row_card(content: ft.Control, key: str) -> ft.Container:
    return stx.Surface(
        content,
        level=1,
        radius=stx.R_TILE,
        padding=ft.Padding.symmetric(horizontal=16, vertical=8),
        key=key,
    )


def IngredientRow(line: IngredientLine, *, on_remove: Callable[[IngredientLine], None]) -> ft.Control:
    quantity = line.quantity
    return _row_card(
        ft.Row(
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Icon(ft.Icons.CIRCLE, size=8, color=stx.ACCENT),
                stx.Text(line.name, 14, stx.INK, stx.W.W_600),
                stx.Text(f"— {quantity}" if quantity else "", 14, stx.MUTED, expand=True),
                stx.IconButton(ft.Icons.CLOSE, "plain", on_click=lambda _: on_remove(line), tooltip="Quitar ingrediente", size=36),
            ],
        ),
        f"ingredient-{line.link_id}",
    )


def StepRow(step: Instruction, *, on_delete: Callable[[Instruction], None]) -> ft.Control:
    return _row_card(
        ft.Row(
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.START,
            controls=[
                ft.Container(
                    stx.Display(str(step.step_number), 13, stx.ON_ACCENT),
                    width=28,
                    height=28,
                    border_radius=14,
                    bgcolor=stx.ACCENT,
                    alignment=ft.Alignment.CENTER,
                    margin=ft.Margin.only(top=6),
                ),
                ft.Container(
                    stx.Text(step.instruction, 14, stx.INK, selectable=True),
                    expand=True,
                    padding=ft.Padding.symmetric(vertical=6),
                ),
                stx.IconButton(ft.Icons.DELETE_OUTLINE_ROUNDED, "plain", on_click=lambda _: on_delete(step), tooltip="Eliminar paso", size=36),
            ],
        ),
        f"step-{step.id}",
    )


def RecipeDetailView(
    detail: RecipeDetail,
    *,
    on_edit: Callable[[], None],
    on_delete: Callable[[], None],
    on_add_ingredient: Callable[[], None],
    on_remove_ingredient: Callable[[IngredientLine], None],
    on_add_step: Callable[[], None],
    on_delete_step: Callable[[Instruction], None],
) -> ft.Control:
    ingredients = [IngredientRow(line, on_remove=on_remove_ingredient) for line in detail.ingredients] or [
        EmptyHint("No has agregado ingredientes aún.")
    ]
    steps = [StepRow(step, on_delete=on_delete_step) for step in detail.instructions] or [
        EmptyHint("No has agregado pasos o instrucciones aún.")
    ]

    return ft.ListView(
        expand=True,
        spacing=20,
        controls=[
            RecipeHeader(detail, on_edit=on_edit, on_delete=on_delete),
            SectionCard(
                "Ingredientes",
                icon=ft.Icons.ECO_ROUNDED,
                kind="ok",
                count=len(detail.ingredients),
                action_label="Agregar",
                on_action=on_add_ingredient,
                spacing=8,
                children=ingredients,
            ),
            SectionCard(
                "Preparación y pasos",
                icon=ft.Icons.FORMAT_LIST_NUMBERED_ROUNDED,
                kind="accent",
                count=len(detail.instructions),
                action_label="Agregar paso",
                on_action=on_add_step,
                spacing=10,
                children=steps,
            ),
        ],
    )
