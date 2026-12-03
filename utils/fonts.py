"""Fuentes en Flet: registro, tema global, estilos de texto y alternativas.

Muestra:
    * ``page.fonts``: registrar fuentes remotas (URL) o locales (``assets/``).
    * ``ft.Theme(font_family=...)``: fuente por defecto de toda la app.
    * ``ft.Text(font_family=..., weight=..., italic=...)`` y ``ft.TextStyle``.
    * ``ft.TextSpan``: varios estilos dentro de un mismo texto.
    * ``font_family_fallback``: qué usar si la fuente no carga (sin red).

Ejecutar:
    flet run fonts.py
    python3 fonts.py

Las fuentes remotas necesitan red la primera vez; sin ella Flet usa la
fuente de respaldo y la app sigue funcionando.
"""

import flet as ft

GF = "https://github.com/google/fonts/raw/main/ofl"

# Nombre con el que se usará la fuente -> URL (o ruta relativa a assets/).
FONTS = {
    "Pacifico": f"{GF}/pacifico/Pacifico-Regular.ttf",
    "Lobster": f"{GF}/lobster/Lobster-Regular.ttf",
    "Roboto Mono": f"{GF}/robotomono/RobotoMono%5Bwght%5D.ttf",
}

# Fuentes ya instaladas en el sistema (no hay que registrarlas).
SYSTEM_FONTS = ("Menlo", "Georgia", "Courier New", "Helvetica")

SAMPLE = "El veloz murciélago hindú comía feliz cardillo y kiwi"

WEIGHTS = (
    ("W_100", ft.FontWeight.W_100),
    ("W_300", ft.FontWeight.W_300),
    ("W_400", ft.FontWeight.W_400),
    ("W_600", ft.FontWeight.W_600),
    ("W_900", ft.FontWeight.W_900),
)


@ft.component
def Section(title: str, *controls: ft.Control) -> ft.Control:
    """Tarjeta con título para agrupar cada demostración."""
    return ft.Container(
        padding=20,
        border_radius=16,
        bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
        content=ft.Column(
            spacing=10,
            controls=[
                ft.Text(
                    title.upper(),
                    size=12,
                    weight=ft.FontWeight.W_700,
                    color=ft.Colors.PRIMARY,
                    style=ft.TextStyle(letter_spacing=1.5),
                ),
                *controls,
            ],
        ),
    )


@ft.component
def FontsDemo() -> ft.Control:
    family, set_family = ft.use_state("Pacifico")
    size, set_size = ft.use_state(28.0)
    bold, set_bold = ft.use_state(False)
    italic, set_italic = ft.use_state(False)

    return ft.SafeArea(
        content=ft.Column(
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,
            spacing=16,
            controls=[
                # --- 1. Tema global -------------------------------------
                ft.Text(
                    "Fuentes en Flet",
                    theme_style=ft.TextThemeStyle.DISPLAY_SMALL,
                    weight=ft.FontWeight.W_700,
                ),
                ft.Text(
                    "Este texto usa la fuente del tema (Roboto Mono).",
                    color=ft.Colors.ON_SURFACE_VARIANT,
                ),
                # --- 2. Selector interactivo ----------------------------
                Section(
                    "Probador",
                    ft.Dropdown(
                        label="Familia",
                        value=family,
                        width=260,
                        border_radius=10,
                        on_select=lambda e: set_family(e.control.value),
                        options=[
                            ft.DropdownOption(key=name, text=name)
                            for name in (*FONTS, *SYSTEM_FONTS)
                        ],
                    ),
                    ft.Row(
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Text("Tamaño"),
                            ft.Slider(
                                expand=True,
                                min=12,
                                max=64,
                                divisions=26,
                                value=size,
                                label="{value}",
                                on_change=lambda e: set_size(e.control.value),
                            ),
                            ft.Text(f"{size:.0f}", width=28),
                        ],
                    ),
                    ft.Row(
                        controls=[
                            ft.Chip(
                                label="Negrita",
                                selected=bold,
                                width= 200,
                                on_select=lambda e: set_bold(e.control.selected),
                            ),
                            ft.Chip(
                                label="Cursiva",
                                selected=italic,
                                width= 200,
                                on_select=lambda e: set_italic(e.control.selected),
                            ),
                        ],
                    ),
                    ft.Text(
                        SAMPLE,
                        font_family=family,
                        font_family_fallback=["Helvetica", "Arial"],
                        size=size,
                        weight=ft.FontWeight.W_700 if bold else ft.FontWeight.W_400,
                        italic=italic,
                        selectable=True,
                        max_lines=3,
                        overflow=ft.TextOverflow.ELLIPSIS,
                    ),
                ),
                # --- 3. Pesos --------------------------------------------
                Section(
                    "Pesos (FontWeight)",
                    *[
                        ft.Text(
                            f"{name}  ·  {SAMPLE[:32]}",
                            weight=weight,
                            size=16,
                            key=name,
                        )
                        for name, weight in WEIGHTS
                    ],
                ),
                # --- 4. Decoración, espaciado y sombra -------------------
                Section(
                    "TextStyle",
                    ft.Text(
                        "Subrayado ondulado",
                        size=20,
                        style=ft.TextStyle(
                            decoration=ft.TextDecoration.UNDERLINE,
                            decoration_style=ft.TextDecorationStyle.WAVY,
                            decoration_color=ft.Colors.RED,
                            decoration_thickness=2,
                        ),
                    ),
                    ft.Text(
                        "Espaciado entre letras",
                        size=20,
                        style=ft.TextStyle(letter_spacing=6, word_spacing=12),
                    ),
                    ft.Text(
                        "Sombra y fondo",
                        size=26,
                        font_family="Lobster",
                        style=ft.TextStyle(
                            color=ft.Colors.WHITE,
                            bgcolor=ft.Colors.INDIGO,
                            shadow=ft.BoxShadow(
                                blur_radius=6,
                                color=ft.Colors.BLACK_54,
                                offset=ft.Offset(2, 2),
                            ),
                        ),
                    ),
                    ft.Text(
                        "Interlineado amplio: la altura de línea se "
                        "controla con height. Aquí vale 2.0 veces el tamaño.",
                        size=15,
                        style=ft.TextStyle(height=2.0),
                    ),
                ),
                # --- 5. Spans: estilos mezclados -------------------------
                Section(
                    "TextSpan",
                    ft.Text(
                        size=18,
                        spans=[
                            ft.TextSpan("Normal, "),
                            ft.TextSpan(
                                "negrita, ",
                                style=ft.TextStyle(weight=ft.FontWeight.BOLD),
                            ),
                            ft.TextSpan(
                                "cursiva, ",
                                style=ft.TextStyle(italic=True),
                            ),
                            ft.TextSpan(
                                "Pacifico ",
                                style=ft.TextStyle(
                                    font_family="Pacifico",
                                    color=ft.Colors.PINK,
                                ),
                            ),
                            ft.TextSpan(
                                "y un enlace.",
                                url="https://flet.dev",
                                style=ft.TextStyle(
                                    color=ft.Colors.BLUE,
                                    decoration=ft.TextDecoration.UNDERLINE,
                                ),
                            ),
                        ],
                    ),
                ),
                # --- 6. Estilos del tema (Material 3) --------------------
                Section(
                    "TextThemeStyle",
                    *[
                        ft.Text(style.value, theme_style=style, key=style.value)
                        for style in (
                            ft.TextThemeStyle.HEADLINE_MEDIUM,
                            ft.TextThemeStyle.TITLE_LARGE,
                            ft.TextThemeStyle.BODY_MEDIUM,
                            ft.TextThemeStyle.LABEL_SMALL,
                        )
                    ],
                ),
            ],
        ),
    )


def main(page: ft.Page) -> None:
    page.title = "Utils · Fonts"
    page.scroll = ft.ScrollMode.AUTO
    page.padding = 24
    page.theme_mode = ft.ThemeMode.DARK

    # 1) Registrar: nombre -> URL o ruta dentro de `assets/`.
    page.fonts = FONTS

    # 2) Fuente por defecto de toda la aplicación.
    page.theme = ft.Theme(
        font_family="Roboto Mono",
        color_scheme_seed=ft.Colors.INDIGO,
        text_theme=ft.TextTheme(
            body_medium=ft.TextStyle(size=15, height=1.4),
        ),
    )

    page.render(FontsDemo)


if __name__ == "__main__":
    ft.run(main)
