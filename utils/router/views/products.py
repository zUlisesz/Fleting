"""Catálogo de productos y su tarjeta."""

import flet as ft

from .data import PRODUCTS, Product
from .widgets import Gradient, Pill, SectionTitle


@ft.component
def ProductCard(product: Product) -> ft.Control:
    page = ft.context.page
    return ft.Container(
        border_radius=22,
        bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        ink=True,
        on_click=lambda e: page.navigate(f"/products/{product.id}"),
        content=ft.Column(
            spacing=0,
            controls=[
                Gradient(
                    colors=product.colors,
                    height=110,
                    radius=0,
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.START,
                        controls=[
                            ft.Icon(product.icon, size=48, color=ft.Colors.WHITE),
                            Pill(f"{product.rating}", ft.Icons.STAR_ROUNDED, light=True),
                        ],
                    ),
                ),
                ft.Container(
                    padding=16,
                    content=ft.Column(
                        spacing=4,
                        controls=[
                            ft.Text(product.name, size=16, weight=ft.FontWeight.W_700),
                            ft.Text(
                                product.tagline,
                                size=12,
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                                color=ft.Colors.ON_SURFACE_VARIANT,
                            ),
                            ft.Text(
                                f"${product.price:,.2f}",
                                size=18,
                                weight=ft.FontWeight.W_800,
                                color=ft.Colors.PRIMARY,
                            ),
                        ],
                    ),
                ),
            ],
        ),
    )


@ft.component
def ProductsView() -> ft.Control:
    return ft.Column(
        spacing=16,
        controls=[
            SectionTitle("Productos", f"{len(PRODUCTS)} artículos disponibles"),
            ft.ResponsiveRow(
                spacing=12,
                run_spacing=12,
                controls=[
                    ft.Container(
                        key=p.id,
                        col={"xs": 12, "sm": 6, "lg": 3},
                        content=ProductCard(p),
                    )
                    for p in PRODUCTS.values()
                ],
            ),
        ],
    )
