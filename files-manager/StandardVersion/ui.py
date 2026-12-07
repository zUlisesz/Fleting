"""Componentes del gestor de archivos con el Estándar UI (``import Standard as stx``)."""

from __future__ import annotations

import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import flet as ft

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))  # shell.py, compartido por ambas interfaces
sys.path.append(str(AQUI.parents[1] / "standard"))  # paquete Standard del repo (al final: standard/main.py no debe tapar el nuestro)

import Standard as stx
from shell import describe


@dataclass(frozen=True)
class Notice:
    """Mensaje breve para el usuario (snackbar)."""

    text: str
    error: bool = False


def Header() -> ft.Control:
    return ft.Row(
        spacing=14,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            stx.IconBadge(ft.Icons.FOLDER_COPY_OUTLINED),
            ft.Column(
                spacing=0,
                tight=True,
                expand=True,
                controls=[
                    stx.Display("Gestor de archivos", 28),
                    stx.Text("Explora y organiza tus carpetas locales.", 13, stx.MUTED),
                ],
            ),
            stx.DarkModeSwitch("Oscuro"),
        ],
    )


def LocationBar(
    location: str,
    *,
    can_go_up: bool,
    on_up: Callable[[], None],
    on_refresh: Callable[[], None],
) -> ft.Control:
    """Ruta actual con botones para subir un nivel y actualizar."""
    return ft.Row(
        spacing=12,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            stx.IconButton(
                ft.Icons.ARROW_UPWARD_ROUNDED,
                "tonal",
                on_click=lambda _: on_up(),
                tooltip="Subir un nivel",
                size=40,
            ) if can_go_up else ft.Container(
                stx.IconButton(ft.Icons.ARROW_UPWARD_ROUNDED, "tonal", tooltip="Subir un nivel", size=40),
                opacity=0.4,  # sin handler: el estándar no ofrece ``disabled`` en ``IconButton``
            ),
            ft.Column(
                spacing=2,
                tight=True,
                expand=True,
                controls=[
                    stx.Label("Ubicación actual"),
                    stx.Mono(location, 13, stx.INK, selectable=True),
                ],
            ),
            stx.IconButton(ft.Icons.REFRESH_ROUNDED, "plain", on_click=lambda _: on_refresh(), tooltip="Actualizar", size=40),
        ],
    )


@ft.component
def SearchBar(
    query: str,
    *,
    on_change: Callable[[str], None],
    on_new_folder: Callable[[], None],
    on_clear: Callable[[], None],
) -> ft.Control:
    """Buscador por nombre (solo carpeta actual) y botón de nueva carpeta.

    ``stx.Input`` guarda su propio texto: ``App`` cambia la ``key`` de este componente
    cuando la búsqueda se limpia desde fuera (al cambiar de carpeta o con la «x»).
    """
    return ft.Row(
        spacing=12,
        vertical_alignment=ft.CrossAxisAlignment.START,
        controls=[
            stx.Input(
                "Buscar en esta carpeta",
                query,
                hint="Nombre del elemento",
                helper="Solo busca entre los elementos de la carpeta actual",
                on_change=on_change,
                expand=True,
            ),
            ft.Container(
                ft.Row(
                    spacing=8,
                    controls=[
                        *([stx.IconButton(ft.Icons.CLOSE, "plain", on_click=lambda _: on_clear(), tooltip="Limpiar búsqueda", size=40)] if query else []),
                        stx.Button("Nueva carpeta", "tonal", on_click=lambda _: on_new_folder(), icon=ft.Icons.CREATE_NEW_FOLDER_OUTLINED),
                    ],
                ),
                padding=ft.Padding.only(top=22),  # alinea con el campo: la etiqueta ocupa esa altura
            ),
        ],
    )


def EntryRow(
    path: Path,
    *,
    on_open: Callable[[str], None],
    on_rename: Callable[[str], None],
    on_delete: Callable[[str], None],
) -> ft.Control:
    """Fila de un archivo o carpeta con sus acciones."""
    is_directory = path.is_dir()
    return stx.Surface(
        ft.Row(
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                stx.IconBadge(
                    ft.Icons.FOLDER_ROUNDED if is_directory else ft.Icons.FILE_PRESENT_OUTLINED,
                    "accent" if is_directory else "neutral",
                    40,
                ),
                ft.Column(
                    spacing=2,
                    tight=True,
                    expand=True,
                    controls=[
                        stx.Text(path.name, 15, stx.INK, stx.W.W_600),
                        stx.Text(describe(path), 12, stx.MUTED),
                    ],
                ),
                stx.IconButton(ft.Icons.EDIT_OUTLINED, "tonal", on_click=lambda _: on_rename(path.name), tooltip="Renombrar", size=40),
                stx.IconButton(ft.Icons.DELETE_OUTLINE, "plain", on_click=lambda _: on_delete(path.name), tooltip="Eliminar", size=40),
                stx.IconButton(
                    ft.Icons.ARROW_FORWARD_IOS_ROUNDED,
                    "plain",
                    on_click=(lambda _: on_open(path.name)) if is_directory else None,
                    tooltip="Abrir carpeta" if is_directory else "No es una carpeta",
                    size=40,
                ),
            ],
        ),
        level=1,
        radius=stx.R_TILE,
        padding=ft.Padding.symmetric(horizontal=16, vertical=10),
        key=f"entry-{path.name}",
    )


def EmptyState(message: str) -> ft.Control:
    return ft.Container(
        stx.Text(message, 15, stx.MUTED, text_align=ft.TextAlign.CENTER),
        padding=24,
        alignment=ft.Alignment.CENTER,
    )


# Diálogos
# Cada diálogo es un componente que se muestra mientras está montado
# (``ft.use_dialog``) y se cierra al desmontarse.

def _dialog(heading: str, body: list[ft.Control], actions: list[ft.Control], icon: ft.IconData, kind: str,
            on_dismiss: Callable[[], None]) -> ft.AlertDialog:
    """Diálogo con la forma de ``stx.Modal`` pero con contenido propio (``stx.Modal`` solo admite texto)."""
    return ft.AlertDialog(
        content=ft.Container(
            ft.Column(
                [
                    stx.IconBadge(icon, kind, 48),
                    stx.Display(heading, 24),
                    *body,
                    ft.Row(actions, alignment=ft.MainAxisAlignment.END, spacing=10),
                ],
                spacing=16,
                tight=True,
            ),
            width=380,
        ),
        content_padding=24,
        on_dismiss=lambda _: on_dismiss(),
    )


@ft.component
def NameDialog(
    title: str,
    *,
    label: str,
    confirm_label: str,
    on_submit: Callable[[str], None],
    on_close: Callable[[], None],
    initial: str = "",
) -> ft.Control:
    """Pide un nombre. ``on_submit`` puede lanzar ``OSError``/``ValueError``.
    El mensaje de la excepción se muestra bajo el campo y el diálogo sigue abierto.
    """
    text, set_text = ft.use_state(initial)
    error, set_error = ft.use_state(None)

    def submit(_=None) -> None:
        try:
            on_submit(text)
        except (OSError, ValueError) as exc:
            set_error(str(exc))

    def changed(e: ft.Event) -> None:
        set_text(e.control.value)
        set_error(None)

    ft.use_dialog(
        _dialog(
            title,
            [
                # TextField nativo: el tema del estándar ya lo estiliza y admite ``error``, ``autofocus`` y ``on_submit``.
                ft.TextField(label=label, value=text, error=error, autofocus=True, on_change=changed, on_submit=submit),
            ],
            [
                stx.Button("Cancelar", "secondary", on_click=lambda _: on_close()),
                stx.Button(confirm_label, "primary", on_click=submit),
            ],
            ft.Icons.DRIVE_FILE_RENAME_OUTLINE if initial else ft.Icons.CREATE_NEW_FOLDER_OUTLINED,
            "accent",
            on_close,
        )
    )
    return ft.Container(visible=False)


@ft.component
def ConfirmDeleteDialog(
    name: str,
    *,
    on_confirm: Callable[[], None],
    on_close: Callable[[], None],
) -> ft.Control:
    ft.use_dialog(
        stx.Modal(
            "¿Eliminar este elemento?",
            f"{name}. La acción no se puede deshacer.",
            [
                stx.Button("Cancelar", "secondary", on_click=lambda _: on_close()),
                stx.Button("Eliminar", "danger", on_click=lambda _: on_confirm()),
            ],
            icon=ft.Icons.DELETE_OUTLINE,
            on_dismiss=lambda _: on_close(),
        )
    )
    return ft.Container(visible=False)


@ft.component
def Toast(notice: Notice, *, on_dismiss: Callable[[], None]) -> ft.Control:
    fg = stx.ON_ERROR if notice.error else stx.ON_INVERSE
    ft.use_dialog(
        ft.SnackBar(
            content=ft.Row(
                [
                    ft.Icon(ft.Icons.ERROR_OUTLINE if notice.error else ft.Icons.CHECK_ROUNDED, size=18,
                            color=stx.ON_ERROR if notice.error else stx.INVERSE_ACCENT),
                    stx.Text(notice.text, 14, fg, stx.W.W_500),
                ],
                spacing=12,
            ),
            bgcolor=stx.ERROR if notice.error else None,
            width=420,
            on_dismiss=lambda _: on_dismiss(),
        )
    )
    return ft.Container(visible=False)
