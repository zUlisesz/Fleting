"""Atajos de teclado en Flet: ``page.on_keyboard_event`` con hooks.

Muestra:
    * Registrar y quitar el manejador con ``ft.use_effect`` (setup + cleanup).
    * Leer ``e.key``, ``e.ctrl``, ``e.shift``, ``e.alt`` y ``e.meta``.
    * Tabla de atajos -> acciones, sin ``if`` en cadena.
    * Atajos que cambian estado: contador, tema, panel de ayuda y búsqueda.
    * Foco: ``ft.use_ref`` + ``TextField.focus()`` para enfocar la búsqueda.

Atajos (Cmd en macOS, Ctrl en el resto):
    ↑ / ↓         sumar / restar 1 al contador
    Shift + ↑/↓   sumar / restar 10
    R             reiniciar
    Ctrl|Cmd + K  enfocar la búsqueda
    Ctrl|Cmd + D  alternar tema claro/oscuro
    ?             mostrar / ocultar ayuda
    Escape        cerrar ayuda y limpiar búsqueda

Ejecutar:

    flet run keyboard_shortcuts.py
    python3 keyboard_shortcuts.py
"""

from dataclasses import dataclass

import flet as ft


@dataclass(frozen=True)
class Shortcut:
    """Descripción de un atajo; sirve para dibujar la ayuda y para filtrarlo."""

    keys: str
    description: str
    icon: ft.IconData


SHORTCUTS = (
    Shortcut("↑ / ↓", "Sumar / restar 1", ft.Icons.UNFOLD_MORE),
    Shortcut("Shift + ↑ / ↓", "Sumar / restar 10", ft.Icons.KEYBOARD_DOUBLE_ARROW_UP),
    Shortcut("R", "Reiniciar contador", ft.Icons.RESTART_ALT),
    Shortcut("Ctrl/Cmd + K", "Enfocar búsqueda", ft.Icons.SEARCH),
    Shortcut("Ctrl/Cmd + D", "Alternar tema", ft.Icons.DARK_MODE),
    Shortcut("?", "Mostrar / ocultar ayuda", ft.Icons.HELP_OUTLINE),
    Shortcut("Escape", "Cerrar ayuda y limpiar", ft.Icons.CLOSE),
)


@ft.component
def Key(label: str) -> ft.Control:
    """Pastilla con aspecto de tecla."""
    return ft.Container(
        content=ft.Text(label, size=12, weight=ft.FontWeight.W_600, font_family="Menlo"),
        padding=ft.Padding.symmetric(horizontal=8, vertical=3),
        border_radius=6,
        bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
        border=ft.Border.all(1, ft.Colors.OUTLINE),
        shadow=ft.BoxShadow(
            offset=ft.Offset(0, 2),
            blur_radius=0,
            color=ft.Colors.OUTLINE_VARIANT,
        ),
    )


@ft.component
def KeyboardShortcutsDemo() -> ft.Control:
    page = ft.context.page

    count, set_count = ft.use_state(0)
    dark, set_dark = ft.use_state(False)
    show_help, set_show_help = ft.use_state(True)
    query, set_query = ft.use_state("")
    last_key, set_last_key = ft.use_state("—")
    search = ft.use_ref()  # referencia al TextField para llamar a focus()

    # Cada atajo es una función; el manejador solo busca en la tabla.
    def handle_key(e: ft.KeyboardEvent) -> None:
        mod = e.ctrl or e.meta  # Ctrl en Windows/Linux, Cmd en macOS
        set_last_key(
            "+".join(
                part
                for part, on in (
                    ("Ctrl", e.ctrl),
                    ("Shift", e.shift),
                    ("Alt", e.alt),
                    ("Cmd", e.meta),
                )
                if on
            )
            + ("+" if e.ctrl or e.shift or e.alt or e.meta else "")
            + e.key
        )

        step = 10 if e.shift else 1
        if e.key == "Arrow Up":
            set_count(count + step)
        elif e.key == "Arrow Down":
            set_count(count - step)
        elif e.key == "R" and not mod:
            set_count(0)
        elif e.key == "K" and mod:
            if search.current:
                search.current.focus()
        elif e.key == "D" and mod:
            set_dark(not dark)
        elif e.key == "?" or (e.key == "Slash" and e.shift):
            set_show_help(not show_help)
        elif e.key == "Escape":
            set_show_help(False)
            set_query("")

    # Se vuelve a registrar tras cada render para que el manejador vea el
    # estado actual; el cleanup evita acumular manejadores viejos.
    def attach():
        page.on_keyboard_event = handle_key

    def detach():
        page.on_keyboard_event = None

    ft.use_effect(attach, cleanup=detach)

    # El tema es parte del estado de la app.
    page.theme_mode = ft.ThemeMode.DARK if dark else ft.ThemeMode.LIGHT

    term = query.strip().casefold()
    visible = [
        s for s in SHORTCUTS if term in s.description.casefold() or term in s.keys.casefold()
    ]

    return ft.SafeArea(
        content=ft.Column(
            expand=True,
            spacing=20,
            scroll=ft.ScrollMode.AUTO,
            controls=[
                ft.Text(
                    "Atajos de teclado",
                    theme_style=ft.TextThemeStyle.HEADLINE_MEDIUM,
                    weight=ft.FontWeight.W_700,
                ),
                # --- Contador controlado por teclado ---------------------
                ft.Container(
                    padding=24,
                    border_radius=20,
                    bgcolor=ft.Colors.PRIMARY_CONTAINER,
                    alignment=ft.Alignment.CENTER,
                    animate=ft.Animation(150, ft.AnimationCurve.EASE_OUT),
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=4,
                        controls=[
                            ft.Text(
                                str(count),
                                size=64,
                                weight=ft.FontWeight.W_800,
                                color=ft.Colors.ON_PRIMARY_CONTAINER,
                            ),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.CENTER,
                                spacing=6,
                                controls=[
                                    ft.Text("Última tecla:", size=12),
                                    Key(last_key),
                                ],
                            ),
                        ],
                    ),
                ),
                # --- Búsqueda (se enfoca con Ctrl/Cmd+K) ------------------
                ft.TextField(
                    ref=search,
                    value=query,
                    hint_text="Filtrar atajos…",
                    prefix_icon=ft.Icons.SEARCH,
                    suffix=Key("Ctrl/Cmd + K"),
                    border_radius=12,
                    dense=True,
                    on_change=lambda e: set_query(e.control.value),
                ),
                # --- Ayuda plegable ----------------------------------------
                ft.AnimatedSwitcher(
                    transition=ft.AnimatedSwitcherTransition.FADE,
                    duration=200,
                    content=ft.Container(
                        key="help" if show_help else "no-help",
                        content=(
                            ft.Column(
                                spacing=2,
                                controls=[
                                    ft.ListTile(
                                        key=s.keys,
                                        dense=True,
                                        leading=ft.Icon(s.icon, size=20),
                                        title=ft.Text(s.description),
                                        trailing=Key(s.keys),
                                    )
                                    for s in visible
                                ]
                                or [ft.Text("Sin resultados")],
                            )
                            if show_help
                            else ft.Text(
                                "Pulsa ? para ver los atajos.",
                                color=ft.Colors.ON_SURFACE_VARIANT,
                            )
                        ),
                    ),
                ),
            ],
        ),
    )


def main(page: ft.Page) -> None:
    page.title = "Utils · Keyboard shortcuts"
    page.padding = 24
    page.scroll = ft.ScrollMode.AUTO
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.TEAL)
    page.dark_theme = ft.Theme(color_scheme_seed=ft.Colors.TEAL)
    page.render(KeyboardShortcutsDemo)


if __name__ == "__main__":
    ft.run(main)
