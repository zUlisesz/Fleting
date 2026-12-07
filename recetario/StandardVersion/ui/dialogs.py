"""Diálogos de captura y confirmación, con el Estándar UI.

Cada diálogo es un componente que se muestra mientras está montado
(``ft.use_dialog``) y se cierra al desmontarse; el padre decide cuándo montarlo.
Los formularios llaman a ``on_submit``: si lanza ``ValueError`` o ``StorageError``,
el mensaje aparece en el diálogo y este sigue abierto.

Los campos son ``ft.TextField`` nativos (el tema del estándar ya los estiliza y admiten
``autofocus``, ``on_submit`` y campos multilínea, que ``stx.Input`` no ofrece).
"""

from collections.abc import Callable

import flet as ft

import Standard as stx
from database import StorageError

FORM_ERRORS = (ValueError, StorageError)


def _form_dialog(
    heading: str,
    fields: list[ft.Control],
    error: str | None,
    *,
    icon: ft.IconData,
    confirm_label: str,
    on_confirm: Callable[[], None],
    on_close: Callable[[], None],
    width: int = 400,
) -> ft.AlertDialog:
    """Diálogo con la forma de ``stx.Modal`` pero con campos propios (``stx.Modal`` solo admite texto)."""
    return ft.AlertDialog(
        content=ft.Container(
            ft.Column(
                [
                    stx.IconBadge(icon, "accent", 48),
                    stx.Display(heading, 24),
                    *fields,
                    *([stx.Text(error, 12, stx.ERROR)] if error else []),
                    ft.Row(
                        [
                            stx.Button("Cancelar", "secondary", on_click=lambda _: on_close()),
                            stx.Button(confirm_label, "primary", on_click=lambda _: on_confirm()),
                        ],
                        alignment=ft.MainAxisAlignment.END,
                        spacing=10,
                    ),
                ],
                spacing=16,
                tight=True,
            ),
            width=width,
        ),
        content_padding=24,
        on_dismiss=lambda _: on_close(),
    )


def _submit_with_errors(submit: Callable[[], None], set_error: Callable[[str | None], None]) -> None:
    try:
        submit()
    except FORM_ERRORS as error:
        set_error(str(error))


@ft.component
def RecipeTitleDialog(
    title: str,
    *,
    confirm_label: str,
    on_submit: Callable[[str], None],
    on_close: Callable[[], None],
    initial: str = "",
    hint: str | None = None,
) -> ft.Control:
    text, set_text = ft.use_state(initial)
    error, set_error = ft.use_state(None)

    def confirm() -> None:
        _submit_with_errors(lambda: on_submit(text), set_error)

    fields: list[ft.Control] = [
        ft.TextField(
            label="Título de la receta",
            value=text,
            autofocus=True,
            on_change=lambda e: set_text(e.control.value),
            on_submit=lambda _: confirm(),
        )
    ]
    if hint:
        fields.insert(0, stx.Text(hint, 13, stx.MUTED))

    ft.use_dialog(
        _form_dialog(
            title, fields, error,
            icon=ft.Icons.EDIT_OUTLINED if initial else ft.Icons.RESTAURANT_MENU,
            confirm_label=confirm_label, on_confirm=confirm, on_close=on_close,
        )
    )
    return ft.Container(visible=False)


@ft.component
def IngredientDialog(
    *,
    on_submit: Callable[[str, str, str], None],
    on_close: Callable[[], None],
) -> ft.Control:
    """``on_submit(nombre, cantidad, unidad)``; cantidad y unidad pueden venir vacías."""
    name, set_name = ft.use_state("")
    amount, set_amount = ft.use_state("")
    unit, set_unit = ft.use_state("")
    error, set_error = ft.use_state(None)

    def confirm() -> None:
        _submit_with_errors(lambda: on_submit(name, amount, unit), set_error)

    ft.use_dialog(
        _form_dialog(
            "Agregar ingrediente",
            [
                stx.Text("Si el ingrediente ya existe en tu catálogo, se reutilizará automáticamente.", 12, stx.MUTED),
                ft.TextField(
                    label="Nombre del ingrediente",
                    hint_text="ej. Jitomate, Sal, Harina...",
                    value=name,
                    autofocus=True,
                    on_change=lambda e: set_name(e.control.value),
                ),
                ft.TextField(
                    label="Cantidad",
                    hint_text="ej. 2, 250, 1/2...",
                    value=amount,
                    on_change=lambda e: set_amount(e.control.value),
                ),
                ft.TextField(
                    label="Unidad de medida",
                    hint_text="ej. piezas, g, ml, tazas...",
                    value=unit,
                    on_change=lambda e: set_unit(e.control.value),
                    on_submit=lambda _: confirm(),
                ),
            ],
            error,
            icon=ft.Icons.ECO_ROUNDED, confirm_label="Agregar", on_confirm=confirm, on_close=on_close, width=420,
        )
    )
    return ft.Container(visible=False)


@ft.component
def StepDialog(
    next_number: int,
    *,
    on_submit: Callable[[int, str], None],
    on_close: Callable[[], None],
) -> ft.Control:
    """``on_submit(número, instrucción)``."""
    number, set_number = ft.use_state(str(next_number))
    text, set_text = ft.use_state("")
    error, set_error = ft.use_state(None)

    def confirm() -> None:
        try:
            step_number = int(number.strip())
        except ValueError:
            set_error("El número de paso debe ser un entero mayor que cero.")
            return
        _submit_with_errors(lambda: on_submit(step_number, text), set_error)

    ft.use_dialog(
        _form_dialog(
            "Agregar instrucción",
            [
                ft.TextField(label="Número de paso", value=number, width=120, on_change=lambda e: set_number(e.control.value)),
                ft.TextField(
                    label="Instrucción detallada",
                    value=text,
                    multiline=True,
                    min_lines=3,
                    max_lines=6,
                    autofocus=True,
                    on_change=lambda e: set_text(e.control.value),
                ),
            ],
            error,
            icon=ft.Icons.FORMAT_LIST_NUMBERED_ROUNDED, confirm_label="Guardar paso", on_confirm=confirm, on_close=on_close, width=440,
        )
    )
    return ft.Container(visible=False)


@ft.component
def ConfirmDeleteDialog(
    title: str,
    message: str,
    *,
    on_confirm: Callable[[], None],
    on_close: Callable[[], None],
) -> ft.Control:
    ft.use_dialog(
        stx.Modal(
            title,
            message,
            [
                stx.Button("Cancelar", "secondary", on_click=lambda _: on_close()),
                stx.Button("Eliminar", "danger", on_click=lambda _: on_confirm()),
            ],
            icon=ft.Icons.DELETE_OUTLINE,
            on_dismiss=lambda _: on_close(),
            width=420,
        )
    )
    return ft.Container(visible=False)
