"""Vista de inicio: portada con degradado, cifras y destacados."""

import flet as ft

from .data import PRODUCTS
from .products import ProductCard
from .widgets import Gradient, Pill, SectionTitle, Stat


@ft.component
def HomeView() -> ft.Control:
    page = ft.context.page
    return ft.Column(
        spacing=24,
        controls=[
            Gradient(
                colors=(ft.Colors.DEEP_PURPLE_400, ft.Colors.INDIGO_200),
                padding=32,
                content=ft.Column(
                    spacing=12,
                    controls=[
                        Pill("Novedades", ft.Icons.AUTO_AWESOME, light=True),
                        ft.Text(
                            "Equipa tu escritorio",
                            size=34,
                            weight=ft.FontWeight.W_800,
                            color=ft.Colors.WHITE,
                        ),
                        ft.Text(
                            "Periféricos seleccionados, envío en 24 h y 30 días de prueba.",
                            size=15,
                            color=ft.Colors.with_opacity(0.9, ft.Colors.WHITE),
                        ),
                        ft.Row(
                            wrap=True,
                            spacing=10,
                            run_spacing=10,
                            controls=[
                                ft.FilledButton(
                                    "Ver productos",
                                    icon=ft.Icons.ARROW_FORWARD,
                                    style=ft.ButtonStyle(
                                        bgcolor=ft.Colors.WHITE,
                                        color=ft.Colors.DEEP_PURPLE,
                                    ),
                                    on_click=lambda e: page.navigate("/products"),
                                ),
                                ft.OutlinedButton(
                                    "Ruta inexistente",
                                    icon=ft.Icons.ERROR_OUTLINE,
                                    style=ft.ButtonStyle(color=ft.Colors.WHITE),
                                    on_click=lambda e: page.navigate("/nada"),
                                ),
                            ],
                        ),
                    ],
                ),
            ),
            ft.ResponsiveRow(
                spacing=12,
                run_spacing=12,
                controls=[
                    ft.Container(col={"xs": 12, "sm": 4}, content=Stat("24 h", "Envío", ft.Icons.LOCAL_SHIPPING_OUTLINED)),
                    ft.Container(col={"xs": 12, "sm": 4}, content=Stat("30 días", "Devolución", ft.Icons.REPLAY)),
                    ft.Container(col={"xs": 12, "sm": 4}, content=Stat("2 años", "Garantía", ft.Icons.VERIFIED_OUTLINED)),
                ],
            ),
            SectionTitle("Destacados", "Los más vendidos de la semana"),
            ft.ResponsiveRow(
                spacing=12,
                run_spacing=12,
                controls=[
                    ft.Container(
                        key=p.id,
                        col={"xs": 12, "sm": 6, "lg": 4},
                        content=ProductCard(p),
                    )
                    for p in list(PRODUCTS.values())[:3]
                ],
            ),
        ],
    )
