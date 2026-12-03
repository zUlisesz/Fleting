"""Router 3 · `manage_views=True`: una `ft.View` por nivel de la ruta (ver README.md).

Cada nivel de la URL es una pantalla apilada con AppBar y botón «atrás»
automáticos (también el gesto y el botón del sistema en móvil). Una ruta
`modal=True` se dibuja encima como diálogo a pantalla completa.

    python3 views_router.py
"""

import sys
from pathlib import Path

import flet as ft

if not __package__:  # Ejecutado como script: hace importable `utils`.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from utils.router.views import (  # noqa: E402
    SEED, AboutView, HomeView, NotFoundView, ProductDetailView, ProductsView,
    load_product,
)


def screen(title: str, body: ft.Control, route: str, **view_kwargs) -> ft.View:
    """Marco común: View con AppBar y contenido con scroll y márgenes."""
    page = ft.context.page
    return ft.View(
        route=route,
        scroll=ft.ScrollMode.AUTO,
        padding=20,
        appbar=ft.AppBar(
            title=ft.Text(title, weight=ft.FontWeight.W_700),
            center_title=False,
            bgcolor=ft.Colors.SURFACE_CONTAINER,
            actions=[
                ft.IconButton(
                    icon=ft.Icons.INFO_OUTLINE,
                    tooltip="Acerca de (modal)",
                    on_click=lambda e: page.navigate("/about"),
                ),
            ],
        ),
        controls=[body],
        **view_kwargs,
    )


@ft.component
def HomeScreen() -> ft.View:
    return screen("Tienda", HomeView(), "/")


@ft.component
def ProductsScreen() -> ft.View:
    return screen("Productos", ProductsView(), "/products")


@ft.component
def ProductScreen() -> ft.View:
    product = ft.use_route_loader_data()
    pid = ft.use_route_params().get("pid", "")
    return screen(product.name if product else "Producto", ProductDetailView(), f"/products/{pid}")


@ft.component
def AboutScreen() -> ft.View:
    # fullscreen_dialog=True: en iOS se presenta como hoja modal.
    return screen("Acerca de", AboutView(), "/about", fullscreen_dialog=True)


@ft.component
def NotFoundScreen() -> ft.View:
    return screen("404", NotFoundView(), "/404")


@ft.component
def App() -> ft.Control:
    return ft.Router(
        manage_views=True,
        not_found=NotFoundScreen,
        routes=[
            ft.Route(index=True, component=HomeScreen),
            ft.Route(
                path="products",
                component=ProductsScreen,
                children=[
                    ft.Route(path=":pid", component=ProductScreen, loader=load_product),
                ],
            ),
            ft.Route(path="about", component=AboutScreen, modal=True),
        ],
    )


def main(page: ft.Page) -> None:
    page.title = "Utils · Router · vistas apiladas"
    page.padding = 0
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=SEED)
    page.render_views(App)  # en lugar de page.render: el Router devuelve Views


if __name__ == "__main__":
    ft.run(main)
