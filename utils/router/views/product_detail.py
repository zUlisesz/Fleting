"""Detalle de un producto: usa los datos que entrega el loader de la ruta."""

import flet as ft

from .widgets import Gradient, Pill


@ft.component
def ProductDetailView() -> ft.Control:
    page = ft.context.page
    params = ft.use_route_params()  # {"pid": "2"}
    product = ft.use_route_loader_data()  # lo que devolvió load_product
    added, set_added = ft.use_state(False)

    if product is None:
        return ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=12,
            controls=[
                ft.Icon(ft.Icons.SEARCH_OFF, size=56, color=ft.Colors.ERROR),
                ft.Text(f"No existe el producto {params.get('pid')}", size=18),
                ft.FilledTonalButton("Ver catálogo", on_click=lambda e: page.navigate("/products")),
            ],
        )

    return ft.Column(
        spacing=20,
        controls=[
            Gradient(
                colors=product.colors,
                height=200,
                content=ft.Column(
                    alignment=ft.MainAxisAlignment.END,
                    spacing=6,
                    controls=[
                        ft.Icon(product.icon, size=72, color=ft.Colors.WHITE),
                        ft.Row(
                            spacing=8,
                            controls=[
                                Pill(f"{product.rating} / 5", ft.Icons.STAR_ROUNDED, light=True),
                                Pill(f"ID {product.id}", light=True),
                            ],
                        ),
                    ],
                ),
            ),
            ft.Column(
                spacing=2,
                controls=[
                    ft.Text(product.name, size=28, weight=ft.FontWeight.W_800),
                    ft.Text(product.tagline, color=ft.Colors.ON_SURFACE_VARIANT),
                ],
            ),
            ft.Column(
                spacing=0,
                controls=[
                    ft.ListTile(
                        key=label,
                        dense=True,
                        title=ft.Text(label, color=ft.Colors.ON_SURFACE_VARIANT),
                        trailing=ft.Text(value, weight=ft.FontWeight.W_600),
                    )
                    for label, value in product.specs
                ],
            ),
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Text(f"${product.price:,.2f}", size=26, weight=ft.FontWeight.W_800),
                    ft.FilledButton(
                        "En el carrito" if added else "Añadir al carrito",
                        icon=ft.Icons.CHECK if added else ft.Icons.ADD_SHOPPING_CART,
                        on_click=lambda e: set_added(not added),
                    ),
                ],
            ),
            ft.TextButton(
                "Volver al catálogo",
                icon=ft.Icons.ARROW_BACK,
                on_click=lambda e: page.navigate("/products"),
            ),
        ],
    )
