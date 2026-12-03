"""Temas en Flet: semilla, claro/oscuro/sistema, temas de componentes y subtemas (ver README.md)."""

import flet as ft

SEEDS = {
    "Índigo": ft.Colors.INDIGO,
    "Teal": ft.Colors.TEAL,
    "Rosa": ft.Colors.PINK,
    "Ámbar": ft.Colors.AMBER,
    "Verde": ft.Colors.GREEN,
}

# Roles del ColorScheme que se pintan en la paleta: (rol, fondo, texto encima).
ROLES = (
    ("primary", ft.Colors.PRIMARY, ft.Colors.ON_PRIMARY),
    ("primary_container", ft.Colors.PRIMARY_CONTAINER, ft.Colors.ON_PRIMARY_CONTAINER),
    ("secondary", ft.Colors.SECONDARY, ft.Colors.ON_SECONDARY),
    ("secondary_container", ft.Colors.SECONDARY_CONTAINER, ft.Colors.ON_SECONDARY_CONTAINER),
    ("tertiary", ft.Colors.TERTIARY, ft.Colors.ON_TERTIARY),
    ("tertiary_container", ft.Colors.TERTIARY_CONTAINER, ft.Colors.ON_TERTIARY_CONTAINER),
    ("error", ft.Colors.ERROR, ft.Colors.ON_ERROR),
    ("surface", ft.Colors.SURFACE, ft.Colors.ON_SURFACE),
    ("surface_container_high", ft.Colors.SURFACE_CONTAINER_HIGH, ft.Colors.ON_SURFACE),
    ("inverse_surface", ft.Colors.INVERSE_SURFACE, ft.Colors.ON_INVERSE_SURFACE),
)


def build_theme(seed: str, rounded: bool) -> ft.Theme:
    """Crea un tema a partir de una semilla; `rounded` añade temas de componentes.

    `color_scheme_seed` genera todo el ColorScheme Material 3. Los `*_theme`
    cambian el aspecto por defecto de cada tipo de control sin tocar las vistas.
    """
    if not rounded:
        return ft.Theme(color_scheme_seed=seed, use_material3=True)

    pill = ft.RoundedRectangleBorder(radius=28)
    return ft.Theme(
        color_scheme_seed=seed,
        use_material3=True,
        visual_density=ft.VisualDensity.COMFORTABLE,
        font_family="Helvetica",
        text_theme=ft.TextTheme(
            title_medium=ft.TextStyle(size=18, weight=ft.FontWeight.W_700),
            body_medium=ft.TextStyle(size=15),
        ),
        filled_button_theme=ft.FilledButtonTheme(
            style=ft.ButtonStyle(shape=pill, padding=ft.Padding.symmetric(horizontal=24, vertical=14)),
        ),
        outlined_button_theme=ft.OutlinedButtonTheme(style=ft.ButtonStyle(shape=pill)),
        card_theme=ft.CardTheme(
            elevation=0,
            shape=ft.RoundedRectangleBorder(radius=24),
            margin=0,
        ),
        chip_theme=ft.ChipTheme(shape=pill),
        slider_theme=ft.SliderTheme(track_height=6),
    )


@ft.component
def Swatch(role: str, bg: str, fg: str) -> ft.Control:
    return ft.Container(
        height=64,
        padding=10,
        border_radius=14,
        bgcolor=bg,
        alignment=ft.Alignment.BOTTOM_LEFT,
        content=ft.Text(role, size=11, weight=ft.FontWeight.W_600, color=fg),
    )


@ft.component
def Showcase() -> ft.Control:
    """Controles habituales: heredan todo del tema activo."""
    on, set_on = ft.use_state(True)
    level, set_level = ft.use_state(40.0)
    return ft.Card(
        content=ft.Container(
            padding=20,
            content=ft.Column(
                spacing=14,
                controls=[
                    ft.Text("Controles", theme_style=ft.TextThemeStyle.TITLE_MEDIUM),
                    ft.Row(
                        wrap=True,
                        spacing=8,
                        run_spacing=8,
                        controls=[
                            ft.FilledButton("Filled", icon=ft.Icons.CHECK),
                            ft.FilledTonalButton("Tonal"),
                            ft.OutlinedButton("Outlined"),
                            ft.TextButton("Text"),
                            ft.IconButton(icon=ft.Icons.FAVORITE),
                        ],
                    ),
                    ft.Row(
                        wrap=True,
                        spacing=8,
                        controls=[
                            ft.Chip(label="Chip", leading=ft.Icon(ft.Icons.TAG, size=16)),
                            ft.Chip(label="Seleccionado", selected=True),
                        ],
                    ),
                    ft.TextField(label="Campo de texto", border_radius=12, dense=True),
                    ft.Switch(label="Switch", value=on, on_change=lambda e: set_on(e.control.value)),
                    ft.Slider(min=0, max=100, value=level, on_change=lambda e: set_level(e.control.value)),
                    ft.ProgressBar(value=level / 100),
                ],
            ),
        ),
    )


@ft.component
def ThemesDemo() -> ft.Control:
    page = ft.context.page
    mode, set_mode = ft.use_state(ft.ThemeMode.SYSTEM)
    seed_name, set_seed_name = ft.use_state("Índigo")
    rounded, set_rounded = ft.use_state(False)

    # Aplicar el tema a la página cuando cambie alguna opción.
    def apply():
        theme = build_theme(SEEDS[seed_name], rounded)
        page.theme = theme  # tema claro
        page.dark_theme = build_theme(SEEDS[seed_name], rounded)  # tema oscuro
        page.theme_mode = mode
        page.update()

    ft.use_effect(apply, dependencies=[mode, seed_name, rounded])

    return ft.Column(
        spacing=16,
        controls=[
            ft.Text(
                "Themes",
                theme_style=ft.TextThemeStyle.DISPLAY_SMALL,
                weight=ft.FontWeight.W_700,
            ),
            # --- Controles del tema ------------------------------------
            ft.Card(
                content=ft.Container(
                    padding=20,
                    content=ft.Column(
                        spacing=14,
                        controls=[
                            ft.Text("Modo", theme_style=ft.TextThemeStyle.TITLE_MEDIUM),
                            ft.SegmentedButton(
                                selected=[mode.value],
                                allow_multiple_selection=False,
                                show_selected_icon=False,
                                on_change=lambda e: set_mode(ft.ThemeMode(list(e.control.selected)[0])),
                                segments=[
                                    ft.Segment(value=ft.ThemeMode.LIGHT.value, label="Claro", icon=ft.Icons.LIGHT_MODE),
                                    ft.Segment(value=ft.ThemeMode.DARK.value, label="Oscuro", icon=ft.Icons.DARK_MODE),
                                    ft.Segment(value=ft.ThemeMode.SYSTEM.value, label="Sistema", icon=ft.Icons.BRIGHTNESS_AUTO),
                                ],
                            ),
                            ft.Text("Color semilla", theme_style=ft.TextThemeStyle.TITLE_MEDIUM),
                            ft.Row(
                                spacing=10,
                                controls=[
                                    ft.Container(
                                        key=name,
                                        width=40,
                                        height=40,
                                        border_radius=20,
                                        bgcolor=color,
                                        tooltip=name,
                                        ink=True,
                                        border=ft.Border.all(3, ft.Colors.ON_SURFACE if name == seed_name else ft.Colors.TRANSPARENT),
                                        on_click=lambda e, n=name: set_seed_name(n),
                                    )
                                    for name, color in SEEDS.items()
                                ],
                            ),
                            ft.Switch(
                                label="Temas de componentes (botones, tarjetas y chips redondeados)",
                                value=rounded,
                                on_change=lambda e: set_rounded(e.control.value),
                            ),
                        ],
                    ),
                ),
            ),
            # --- Paleta generada ---------------------------------------
            ft.Text("ColorScheme generado", theme_style=ft.TextThemeStyle.TITLE_MEDIUM),
            ft.ResponsiveRow(
                spacing=8,
                run_spacing=8,
                controls=[
                    ft.Container(key=role, col={"xs": 6, "md": 3}, content=Swatch(role, bg, fg))
                    for role, bg, fg in ROLES
                ],
            ),
            Showcase(),
            # --- Subtema: una isla con su propio tema ---------------------
            # Container(theme=..., theme_mode=...) aplica un tema solo a su contenido.
            ft.Container(
                theme=ft.Theme(color_scheme_seed=ft.Colors.ORANGE),
                theme_mode=ft.ThemeMode.DARK,
                border_radius=24,
                content=ft.Container(
                    padding=20,
                    border_radius=24,
                    bgcolor=ft.Colors.SURFACE,
                    content=ft.Column(
                        spacing=10,
                        controls=[
                            ft.Text("Subtema oscuro naranja", color=ft.Colors.ON_SURFACE, weight=ft.FontWeight.W_700),
                            ft.Text(
                                "Container(theme=…, theme_mode=…) no depende del tema de la página.",
                                size=12,
                                color=ft.Colors.ON_SURFACE_VARIANT,
                            ),
                            ft.FilledButton("Botón del subtema", icon=ft.Icons.PALETTE),
                        ],
                    ),
                ),
            ),
        ],
    )


def main(page: ft.Page) -> None:
    page.title = "Utils · Themes"
    page.padding = 24
    page.scroll = ft.ScrollMode.AUTO
    page.render(ThemesDemo)


if __name__ == "__main__":
    ft.run(main)
