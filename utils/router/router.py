"""Router 1 · barra superior + `use_route_outlet` (árbol único, ver README.md).

    python3 router.py
"""

import sys
from pathlib import Path

import flet as ft

if not __package__:  # Ejecutado como script: hace importable `utils`.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from utils.router.views import (  # noqa: E402
    NAV_ITEMS, SEED, AboutView, HomeView, NotFoundView, ProductDetailView,
    ProductsView, load_product,
)


@ft.component
def TopBarShell() -> ft.Control:
    """Layout: barra de enlaces arriba y la ruta hija debajo."""
    page = ft.context.page
    outlet = ft.use_route_outlet()  # componente de la ruta hija que coincide
    location = ft.use_route_location()

    return ft.Column(
        spacing=20,
        controls=[
            ft.Container(
                padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                border_radius=16,
                bgcolor=ft.Colors.SURFACE_CONTAINER,
                content=ft.Row(
                    wrap=True,
                    spacing=8,
                    run_spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.TextButton(
                            key=item.path,
                            content=item.label,
                            icon=item.selected_icon if ft.is_route_active(item.path, exact=item.exact) else item.icon,
                            style=ft.ButtonStyle(
                                bgcolor=(
                                    ft.Colors.PRIMARY_CONTAINER
                                    if ft.is_route_active(item.path, exact=item.exact)
                                    else None
                                ),
                                shape=ft.RoundedRectangleBorder(radius=12),
                            ),
                            on_click=lambda e, p=item.path: page.navigate(p),
                        )
                        for item in NAV_ITEMS
                    ],
                ),
            ),
            ft.Text(f"Ruta actual: {location}", size=12, italic=True, color=ft.Colors.ON_SURFACE_VARIANT),
            outlet,
        ],
    )


@ft.component
def App() -> ft.Control:
    return ft.Router(
        not_found=NotFoundView,
        routes=[
            # Sin `path` y con hijas: layout que no añade segmento a la URL.
            ft.Route(
                component=TopBarShell,
                children=[
                    ft.Route(index=True, component=HomeView),
                    ft.Route(
                        path="products",
                        children=[
                            ft.Route(index=True, component=ProductsView),
                            ft.Route(path=":pid", component=ProductDetailView, loader=load_product),
                        ],
                    ),
                    ft.Route(path="about", component=AboutView),
                ],
            ),
        ],
    )


def main(page: ft.Page) -> None:
    page.title = "Utils · Router · barra superior"
    page.padding = 24
    page.scroll = ft.ScrollMode.AUTO
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=SEED)
    page.render(App)


if __name__ == "__main__":
    ft.run(main)
