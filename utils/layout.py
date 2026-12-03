"""Maquetación con Row, Column, Stack, wrap y ResponsiveRow (ver README.md)."""

import flet as ft

PALETTE = (
    ft.Colors.INDIGO_400,
    ft.Colors.TEAL_400,
    ft.Colors.AMBER_600,
    ft.Colors.PINK_400,
    ft.Colors.CYAN_600,
    ft.Colors.DEEP_ORANGE_400,
)


@ft.component
def Box(label: str, color: str, width: int | None = None, height: int = 56) -> ft.Control:
    """Cuadro de color con etiqueta, para visualizar el espacio que ocupa."""
    return ft.Container(
        width=width,
        height=height,
        bgcolor=color,
        border_radius=10,
        padding=ft.Padding.symmetric(horizontal=12),
        alignment=ft.Alignment.CENTER,
        content=ft.Text(label, color=ft.Colors.WHITE, weight=ft.FontWeight.W_600),
    )


@ft.component
def Section(title: str, note: str, content: ft.Control) -> ft.Control:
    return ft.Container(
        padding=20,
        border_radius=16,
        bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
        content=ft.Column(
            spacing=12,
            controls=[
                ft.Text(title, theme_style=ft.TextThemeStyle.TITLE_MEDIUM),
                ft.Text(note, size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                content,
            ],
        ),
    )


@ft.component
def LayoutDemo() -> ft.Control:
    alignment, set_alignment = ft.use_state(ft.MainAxisAlignment.START)
    spacing, set_spacing = ft.use_state(8.0)

    return ft.Column(
        spacing=16,
        controls=[
            ft.Text(
                "Layout",
                theme_style=ft.TextThemeStyle.DISPLAY_SMALL,
                weight=ft.FontWeight.W_700,
            ),
            # --- Row: alignment y spacing interactivos --------------------
            Section(
                "Row",
                "MainAxisAlignment reparte el espacio libre; spacing separa hijos.",
                ft.Column(
                    spacing=12,
                    controls=[
                        ft.Dropdown(
                            label="alignment",
                            value=alignment.name,
                            width=240,
                            border_radius=10,
                            on_select=lambda e: set_alignment(
                                ft.MainAxisAlignment[e.control.value]
                            ),
                            options=[
                                ft.DropdownOption(key=a.name, text=a.name)
                                for a in ft.MainAxisAlignment
                            ],
                        ),
                        ft.Slider(
                            min=0,
                            max=40,
                            divisions=8,
                            value=spacing,
                            label="spacing = {value}",
                            on_change=lambda e: set_spacing(e.control.value),
                        ),
                        ft.Container(
                            padding=8,
                            border=ft.Border.all(1, ft.Colors.OUTLINE),
                            border_radius=12,
                            content=ft.Row(
                                alignment=alignment,
                                spacing=spacing,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    Box("A", PALETTE[0], width=60, height=40),
                                    Box("B", PALETTE[1], width=60, height=70),
                                    Box("C", PALETTE[2], width=60, height=100),
                                ],
                            ),
                        ),
                    ],
                ),
            ),
            # --- expand: reparto proporcional -----------------------------
            Section(
                "expand",
                "Cada hijo recibe espacio proporcional a su valor de expand (1 : 2 : 1).",
                ft.Row(
                    spacing=8,
                    controls=[
                        ft.Container(content=Box("1", PALETTE[0]), expand=1),
                        ft.Container(content=Box("2", PALETTE[1]), expand=2),
                        ft.Container(content=Box("1", PALETTE[2]), expand=1),
                    ],
                ),
            ),
            # --- Column con altura fija y divisores -----------------------
            Section(
                "Column + Divider + VerticalDivider",
                "Con altura fija, alignment reparte el espacio vertical (SPACE_BETWEEN).",
                ft.Container(
                    height=160,
                    content=ft.Row(
                        spacing=0,
                        controls=[
                            ft.Column(
                                expand=True,
                                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                horizontal_alignment=ft.CrossAxisAlignment.START,
                                controls=[
                                    ft.Text("Arriba"),
                                    ft.Divider(height=1, thickness=1),
                                    ft.Text("Centro"),
                                    ft.Divider(height=1, thickness=1),
                                    ft.Text("Abajo"),
                                ],
                            ),
                            ft.VerticalDivider(width=24, thickness=1),
                            ft.Column(
                                expand=True,
                                alignment=ft.MainAxisAlignment.CENTER,
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Icon(ft.Icons.CENTER_FOCUS_STRONG, size=40),
                                    ft.Text("Centrado"),
                                ],
                            ),
                        ],
                    ),
                ),
            ),
            # --- Stack: superposición posicionada -------------------------
            Section(
                "Stack",
                "Los hijos se apilan; left/top/right/bottom los posicionan.",
                ft.Stack(
                    width=320,
                    height=180,
                    controls=[
                        ft.Container(
                            expand=True,
                            bgcolor=ft.Colors.BLUE_GREY_100,
                            border_radius=16,
                        ),
                        ft.Container(
                            left=16,
                            top=16,
                            width=90,
                            height=90,
                            bgcolor=PALETTE[0],
                            border_radius=45,
                        ),
                        ft.Container(
                            right=16,
                            bottom=16,
                            width=140,
                            height=70,
                            bgcolor=PALETTE[3],
                            border_radius=12,
                            alignment=ft.Alignment.CENTER,
                            content=ft.Text("right + bottom", color=ft.Colors.WHITE),
                        ),
                        ft.Container(
                            left=0,
                            right=0,
                            bottom=0,
                            height=28,
                            bgcolor=ft.Colors.BLACK_54,
                            alignment=ft.Alignment.CENTER,
                            content=ft.Text("left=0, right=0", size=12, color=ft.Colors.WHITE),
                        ),
                    ],
                ),
            ),
            # --- Wrap: salto de línea automático --------------------------
            Section(
                "Row(wrap=True)",
                "Con wrap=True la fila baja a otra línea cuando no caben más hijos "
                "(run_spacing separa las líneas).",
                ft.Row(
                    wrap=True,
                    spacing=8,
                    run_spacing=8,
                    alignment=ft.MainAxisAlignment.START,
                    controls=[
                        ft.Chip(
                            key=str(n),
                            label=f"Etiqueta {n}",
                            leading=ft.Icon(ft.Icons.TAG, size=16),
                        )
                        for n in range(1, 13)
                    ],
                ),
            ),
            # --- ResponsiveRow: 12 columnas con breakpoints ---------------
            Section(
                "ResponsiveRow",
                "Rejilla de 12 columnas: 12 (móvil) → 6 (md) → 3 (lg). Cambia el ancho de la ventana.",
                ft.ResponsiveRow(
                    spacing=8,
                    run_spacing=8,
                    columns=12,
                    controls=[
                        # Los componentes no admiten `col`: se envuelven.
                        ft.Container(
                            key=str(n),
                            col={"xs": 12, "md": 6, "lg": 3},
                            content=Box(f"col {n}", PALETTE[n % len(PALETTE)], height=64),
                        )
                        for n in range(4)
                    ],
                ),
            ),
        ],
    )


def main(page: ft.Page) -> None:
    page.title = "Utils · Layout"
    page.padding = 24
    page.scroll = ft.ScrollMode.AUTO
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.INDIGO)
    page.render(LayoutDemo)


if __name__ == "__main__":
    ft.run(main)
