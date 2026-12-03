"""Router 2 · navegación adaptable: `NavigationRail` / `NavigationBar` (ver README.md).

    python3 rail_router.py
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

BREAKPOINT = 700  # por debajo: barra inferior; por encima: rail lateral


def selected_index(location: str) -> int:
    """Índice del destino cuyo path es prefijo de la ubicación actual."""
    for i, item in enumerate(NAV_ITEMS):
        if item.exact and location == item.path:
            return i
        if not item.exact and (location == item.path or location.startswith(item.path + "/")):
            return i
    return 0


@ft.component
def AdaptiveShell() -> ft.Control:
    page = ft.context.page
    outlet = ft.use_route_outlet()
    location = ft.use_route_location()
    width, set_width = ft.use_state(page.width or 1000)

    # Escucha el tamaño de la ventana para cambiar de rail a barra inferior.
    def watch_resize():
        page.on_resize = lambda e: set_width(page.width)

        def stop():
            page.on_resize = None

        return stop

    ft.use_effect(watch_resize, dependencies=[])

    wide = width >= BREAKPOINT
    index = selected_index(location)
    go = lambda i: page.navigate(NAV_ITEMS[i].path)  # noqa: E731

    content = ft.Column(
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        controls=[ft.Container(padding=24, content=outlet)],
    )

    if wide:
        return ft.Row(
            expand=True,
            spacing=0,
            controls=[
                ft.NavigationRail(
                    selected_index=index,
                    label_type=ft.NavigationRailLabelType.ALL,
                    min_width=88,
                    bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
                    indicator_color=ft.Colors.PRIMARY_CONTAINER,
                    leading=ft.Container(
                        padding=ft.Padding.only(top=16, bottom=8),
                        content=ft.Icon(ft.Icons.STOREFRONT, size=32, color=ft.Colors.PRIMARY),
                    ),
                    destinations=[
                        ft.NavigationRailDestination(
                            icon=item.icon,
                            selected_icon=item.selected_icon,
                            label=item.label,
                        )
                        for item in NAV_ITEMS
                    ],
                    on_change=lambda e: go(e.control.selected_index),
                ),
                ft.VerticalDivider(width=1),
                content,
            ],
        )

    return ft.Column(
        expand=True,
        spacing=0,
        controls=[
            content,
            ft.NavigationBar(
                selected_index=index,
                destinations=[
                    ft.NavigationBarDestination(
                        icon=item.icon,
                        selected_icon=item.selected_icon,
                        label=item.label,
                    )
                    for item in NAV_ITEMS
                ],
                on_change=lambda e: go(e.control.selected_index),
            ),
        ],
    )


@ft.component
def App() -> ft.Control:
    return ft.Router(
        not_found=NotFoundView,
        routes=[
            ft.Route(
                component=AdaptiveShell,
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
    page.title = "Utils · Router · rail adaptable"
    page.padding = 0
    # El shell ocupa toda la ventana; el scroll vive en su columna de contenido.
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=SEED)
    page.render(App)


if __name__ == "__main__":
    ft.run(main)
