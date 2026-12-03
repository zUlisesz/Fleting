"""Vista «Acerca de» y vista 404."""

import flet as ft

from .widgets import Gradient, SectionTitle

FEATURES = (
    (ft.Icons.ACCOUNT_TREE_OUTLINED, "Rutas anidadas", "Layouts con use_route_outlet()."),
    (ft.Icons.TAG, "Parámetros", "Segmentos dinámicos como :pid."),
    (ft.Icons.DOWNLOAD_OUTLINED, "Loaders", "Datos listos antes de dibujar."),
    (ft.Icons.LAYERS_OUTLINED, "Vistas", "Pila de ft.View con botón atrás."),
)


@ft.component
def AboutView() -> ft.Control:
    return ft.Column(
        spacing=16,
        controls=[
            SectionTitle("Acerca de", "Qué demuestra este ejemplo"),
            ft.ResponsiveRow(
                spacing=12,
                run_spacing=12,
                controls=[
                    ft.Container(
                        key=title,
                        col={"xs": 12, "sm": 6},
                        padding=18,
                        border_radius=18,
                        bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
                        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
                        content=ft.Row(
                            spacing=14,
                            controls=[
                                ft.Icon(icon, size=28, color=ft.Colors.PRIMARY),
                                ft.Column(
                                    spacing=0,
                                    expand=True,
                                    controls=[
                                        ft.Text(title, weight=ft.FontWeight.W_700),
                                        ft.Text(text, size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                                    ],
                                ),
                            ],
                        ),
                    )
                    for icon, title, text in FEATURES
                ],
            ),
        ],
    )


@ft.component
def NotFoundView() -> ft.Control:
    page = ft.context.page
    return ft.Column(
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=12,
        controls=[
            Gradient(
                colors=(ft.Colors.RED_300, ft.Colors.ORANGE_200),
                radius=60,
                padding=24,
                content=ft.Icon(ft.Icons.EXPLORE_OFF, size=64, color=ft.Colors.WHITE),
            ),
            ft.Text("404", size=48, weight=ft.FontWeight.W_800),
            ft.Text("No encontramos esa página.", color=ft.Colors.ON_SURFACE_VARIANT),
            ft.FilledButton("Volver al inicio", icon=ft.Icons.HOME, on_click=lambda e: page.navigate("/")),
        ],
    )
