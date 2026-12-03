"""Piezas visuales pequeñas que reutilizan las vistas."""

import flet as ft

SEED = ft.Colors.DEEP_PURPLE


@ft.component
def Gradient(
    colors: tuple[str, str],
    content: ft.Control | None = None,
    height: int | None = None,
    radius: int = 24,
    padding: int = 24,
) -> ft.Control:
    """Contenedor con degradado diagonal."""
    return ft.Container(
        height=height,
        padding=padding,
        border_radius=radius,
        content=content,
        gradient=ft.LinearGradient(
            begin=ft.Alignment.TOP_LEFT,
            end=ft.Alignment.BOTTOM_RIGHT,
            colors=list(colors),
        ),
    )


@ft.component
def Pill(label: str, icon: ft.IconData | None = None, light: bool = False) -> ft.Control:
    """Etiqueta redondeada; `light=True` para usarla sobre un degradado."""
    fg = ft.Colors.WHITE if light else ft.Colors.ON_SECONDARY_CONTAINER
    return ft.Container(
        padding=ft.Padding.symmetric(horizontal=10, vertical=4),
        border_radius=20,
        bgcolor=ft.Colors.with_opacity(0.22, ft.Colors.WHITE) if light else ft.Colors.SECONDARY_CONTAINER,
        content=ft.Row(
            tight=True,
            spacing=4,
            controls=[
                *([ft.Icon(icon, size=14, color=fg)] if icon else []),
                ft.Text(label, size=12, weight=ft.FontWeight.W_600, color=fg),
            ],
        ),
    )


@ft.component
def Stat(value: str, label: str, icon: ft.IconData) -> ft.Control:
    """Cifra destacada con su etiqueta."""
    return ft.Container(
        padding=16,
        border_radius=18,
        bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
        content=ft.Row(
            spacing=12,
            controls=[
                ft.Container(
                    width=40,
                    height=40,
                    border_radius=12,
                    bgcolor=ft.Colors.PRIMARY_CONTAINER,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(icon, color=ft.Colors.ON_PRIMARY_CONTAINER, size=22),
                ),
                ft.Column(
                    spacing=0,
                    controls=[
                        ft.Text(value, size=20, weight=ft.FontWeight.W_700),
                        ft.Text(label, size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                    ],
                ),
            ],
        ),
    )


@ft.component
def SectionTitle(title: str, subtitle: str | None = None) -> ft.Control:
    return ft.Column(
        spacing=2,
        controls=[
            ft.Text(title, size=22, weight=ft.FontWeight.W_700),
            *(
                [ft.Text(subtitle, size=13, color=ft.Colors.ON_SURFACE_VARIANT)]
                if subtitle
                else []
            ),
        ],
    )
