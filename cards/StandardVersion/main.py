"""Tarjetas de perfil con el Estándar UI (``import Standard as stx``), Flet 1.0.3.

    python3 main.py        # desde esta carpeta, o: flet run
"""

import sys
from pathlib import Path

import flet as ft

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))  # model.py, compartido por ambas interfaces
sys.path.append(str(AQUI.parents[1] / "standard"))  # paquete Standard del repo (al final: standard/main.py no debe tapar el nuestro)

import Standard as stx
from model import User, generate_users

APP_TITLE = "Cards · Perfiles de usuario"
MIN_USUARIOS = 1
MAX_USUARIOS = 12
USUARIOS_INICIALES = 5


def UserCard(user: User) -> ft.Control:
    """Tarjeta de un perfil."""
    return stx.Surface(
        ft.Column(
            spacing=14,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Image(
                    src=user["avatar"],
                    width=100,
                    height=140,
                    fit=ft.BoxFit.COVER,
                    border_radius=stx.R_TILE,
                ),
                stx.Display(user["name"], 16, text_align=ft.TextAlign.CENTER),
                stx.Mono(user["phone"], 12, text_align=ft.TextAlign.CENTER),
                stx.Text(
                    user["address"],
                    12,
                    stx.MUTED,
                    max_lines=2,
                    overflow=ft.TextOverflow.ELLIPSIS,
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
        ),
        padding=20,
    )


@ft.component
def Toolbar(cantidad: int, on_cantidad, on_regenerar) -> ft.Control:
    """Controles: cuántos perfiles mostrar y botón para regenerarlos."""
    return stx.Card(
        ft.Row(
            vertical_alignment=ft.CrossAxisAlignment.END,
            spacing=16,
            controls=[
                ft.Container(
                    stx.Slider(
                        "Perfiles",
                        cantidad,
                        MIN_USUARIOS,
                        MAX_USUARIOS,
                        divisions=MAX_USUARIOS - MIN_USUARIOS,
                        on_change=lambda v: on_cantidad(int(v)),
                    ),
                    expand=True,
                ),
                stx.IconButton(
                    ft.Icons.REFRESH,
                    "tonal",
                    on_click=lambda _: on_regenerar(),
                    tooltip="Regenerar perfiles",
                ),
            ],
        ),
        padding=24,
    )


@ft.component
def App() -> ft.Control:
    cantidad, set_cantidad = ft.use_state(USUARIOS_INICIALES)
    version, set_version = ft.use_state(0)  # cambia al regenerar

    # Solo se recalcula cuando cambia la cantidad o se pide regenerar.
    usuarios = ft.use_memo(lambda: generate_users(cantidad), [cantidad, version])

    return ft.Container(
        padding=32,
        content=ft.Column(
            spacing=24,
            controls=[
                ft.Row(
                    spacing=14,
                    controls=[
                        stx.IconBadge(ft.Icons.PEOPLE_ROUNDED),
                        ft.Column(
                            spacing=0,
                            tight=True,
                            expand=True,
                            controls=[
                                stx.Display("Perfiles de usuario", 24),
                                stx.Text("Datos falsos generados con Faker", 13, stx.MUTED),
                            ],
                        ),
                        stx.DarkModeSwitch("Oscuro"),
                    ],
                ),
                Toolbar(
                    cantidad,
                    on_cantidad=set_cantidad,
                    on_regenerar=lambda: set_version(lambda v: v + 1),
                ),
                ft.ResponsiveRow(
                    columns=12,
                    spacing=16,
                    run_spacing=16,
                    # ``col`` va en un contenedor propio: ResponsiveRow lo lee de sus hijos
                    # directos y un componente no lo expone.
                    controls=[
                        ft.Container(col={"xs": 12, "sm": 6, "lg": 3}, content=UserCard(u))
                        for u in usuarios
                    ],
                ),
            ],
        ),
    )


def main(page: ft.Page) -> None:
    stx.setup_page(page, APP_TITLE)
    page.window.width = 1200
    page.render(App)


if __name__ == "__main__":
    ft.run(main, assets_dir=str(AQUI.parent / "assets"))
