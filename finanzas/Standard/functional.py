"""Componentes con estado del Estándar UI.

Guardan su valor con ``use_state`` y avisan por ``on_change(valor)``. Casi todos son el control nativo
de Flet (``ft.TextField``, ``ft.Dropdown``, ``ft.Switch``, ``ft.Checkbox``, ``ft.RadioGroup``, ``ft.Slider``)
con su etiqueta y sus estados; solo ``Segmented`` se compone con ``Container``, porque
``ft.SegmentedButton`` no puede dibujar el segmento elegido como una pastilla elevada.

- ``Input``: campo relleno sin borde; enfocado sube a superficie con anillo; con error se tiñe de rojo.
- ``Select``: ``ft.Dropdown`` relleno con ✓ en la opción elegida.
- ``Switch``, ``Checkbox``, ``Radio``: nativos con la etiqueta apagada cuando están inactivos.
- ``Slider``: etiqueta y cifra arriba, pista de 8 px.
- ``Segmented``: pista hundida con la opción elegida en superficie.
- ``ChipGroup``: chips de selección (una o varias).
- ``DarkModeSwitch``: interruptor que cambia ``page.theme_mode``.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass

import flet as ft

from .tokens import (
    ACCENT,
    ERROR,
    ERROR_SOFT,
    INK,
    INK_2,
    MONO,
    MUTED,
    R_BUTTON,
    R_FIELD,
    SANS,
    SURFACE,
    SURFACE_2,
    Display,
    Label,
    Mono,
    ring,
    set_dark,
    shadow,
    Text,
    tint,
)
from .visual import Chip


@dataclass
class Option:
    key: str
    label: str = ""

    def __post_init__(self):
        self.label = self.label or self.key


def _options(options: Sequence[Option | str]) -> list[Option]:
    return [o if isinstance(o, Option) else Option(o) for o in options]


# 1 · stx.Input  (ft.TextField relleno en un Container con anillo de foco)
@ft.component
def Input(
    label_text: str,
    value: str = "",
    hint: str | None = None,
    prefix: str | None = None,
    helper: str | None = None,
    validate: Callable[[str], str | None] | None = None,
    on_change: Callable[[str], None] | None = None,
    monospace: bool = False,
    password: bool = False,
    expand: bool | int | None = None,
):
    """Campo con etiqueta. ``validate(valor)`` devuelve el mensaje de error o ``None``."""
    current, set_current = ft.use_state(value)
    focused, set_focused = ft.use_state(False)
    error = validate(current) if validate else None

    def changed(e: ft.Event):
        set_current(e.control.value)
        if on_change:
            on_change(e.control.value)

    font = MONO if monospace else SANS
    fill = ERROR_SOFT if error else SURFACE if focused else SURFACE_2
    field = ft.TextField(
        value=current,
        hint_text=hint,
        prefix=Mono(f"{prefix} ", 15) if prefix else None,
        filled=True,
        fill_color=fill,
        bgcolor=fill,
        border=ft.InputBorder.OUTLINE,
        border_radius=R_FIELD,
        border_width=0,
        border_color=ft.Colors.TRANSPARENT,
        focused_border_width=0,
        focused_border_color=ft.Colors.TRANSPARENT,
        content_padding=ft.Padding.symmetric(horizontal=16, vertical=14),
        text_style=ft.TextStyle(font_family=font, size=15, color=INK),
        hint_style=ft.TextStyle(font_family=font, size=15, color=MUTED),
        cursor_color=ACCENT,
        password=password,
        can_reveal_password=password,
        on_change=changed,
        on_focus=lambda _: set_focused(True),
        on_blur=lambda _: set_focused(False),
    )
    rows: list[ft.Control] = [
        Label(label_text),
        ft.Container(
            field,
            border_radius=R_FIELD,
            shadow=ring(ERROR if error else ACCENT) + shadow(1) if focused else [],
        ),
    ]
    if error:
        rows.append(Text(error, 12, ERROR))
    elif helper:
        rows.append(Text(helper, 12, MUTED))
    return ft.Column(
        rows,
        spacing=6,
        tight=True,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        expand=expand,
    )


# 2 · stx.Select  (ft.Dropdown relleno)
@ft.component
def Select(
    label_text: str,
    options: Sequence[Option | str],
    value: str | None = None,
    on_change: Callable[[str], None] | None = None,
    hint: str | None = None,
):
    """Desplegable nativo a todo el ancho; el menú es una tarjeta flotante con ✓ en la elegida."""
    opts = _options(options)
    current, set_current = ft.use_state(value)

    def selected(e: ft.Event):
        set_current(e.control.value)
        if on_change:
            on_change(e.control.value)

    dropdown = ft.Dropdown(
        value=current,
        options=[ft.DropdownOption(key=o.key, text=o.label) for o in opts],
        hint_text=hint,
        filled=True,
        fill_color=SURFACE_2,
        border=ft.InputBorder.OUTLINE,
        border_radius=R_FIELD,
        border_width=0,
        border_color=ft.Colors.TRANSPARENT,
        focused_border_width=3,
        focused_border_color=tint(ACCENT, 0.25),
        content_padding=ft.Padding.symmetric(horizontal=16, vertical=12),
        text_style=ft.TextStyle(font_family=SANS, size=15, color=INK),
        trailing_icon=ft.Icon(ft.Icons.KEYBOARD_ARROW_DOWN_ROUNDED, size=18, color=MUTED),
        selected_trailing_icon=ft.Icon(ft.Icons.KEYBOARD_ARROW_UP_ROUNDED, size=18, color=MUTED),
        on_select=selected,
        expand=True,
    )
    return ft.Column(
        [Label(label_text), ft.Row([dropdown])],
        spacing=6,
        tight=True,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )


# 3 · stx.Switch  (ft.Switch con etiqueta a la izquierda)
@ft.component
def Switch(
    label_text: str,
    value: bool = False,
    on_change: Callable[[bool], None] | None = None,
):
    """Interruptor nativo; la etiqueta se apaga cuando está inactivo."""
    on, set_on = ft.use_state(value)

    def toggled(e: ft.Event):
        set_on(e.control.value)
        if on_change:
            on_change(e.control.value)

    return ft.Row(
        [Text(label_text, 14, INK if on else INK_2), ft.Switch(value=on, on_change=toggled)],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )


# 4 · stx.Checkbox  (ft.Checkbox)
@ft.component
def Checkbox(
    label_text: str,
    value: bool = False,
    on_change: Callable[[bool], None] | None = None,
):
    """Casilla de esquinas redondas; marcada en acento, vacía hundida."""
    on, set_on = ft.use_state(value)

    def toggled(e: ft.Event):
        set_on(bool(e.control.value))
        if on_change:
            on_change(bool(e.control.value))

    return ft.Checkbox(
        label=label_text,
        value=on,
        label_style=ft.TextStyle(size=14, color=INK if on else INK_2, font_family=SANS),
        on_change=toggled,
    )


# 5 · stx.Radio  (ft.RadioGroup + ft.Radio)
@ft.component
def Radio(
    options: Sequence[Option | str],
    value: str | None = None,
    on_change: Callable[[str], None] | None = None,
):
    """Opción única en columna."""
    opts = _options(options)
    current, set_current = ft.use_state(value)

    def changed(e: ft.Event):
        set_current(e.control.value)
        if on_change:
            on_change(e.control.value)

    return ft.RadioGroup(
        content=ft.Column(
            [
                ft.Radio(
                    value=o.key,
                    label=o.label,
                    label_style=ft.TextStyle(size=14, color=INK if o.key == current else INK_2, font_family=SANS),
                )
                for o in opts
            ],
            spacing=0,
            tight=True,
        ),
        value=current,
        on_change=changed,
    )


# 6 · stx.Slider  (ft.Slider con etiqueta y cifra)
@ft.component
def Slider(
    label_text: str,
    value: float = 0,
    min: float = 0,
    max: float = 100,
    divisions: int | None = None,
    on_change: Callable[[float], None] | None = None,
    fmt: Callable[[float], str] = lambda v: f"{v:.0f}",
):
    """Rango con la cifra actual (``fmt``) a la derecha de la etiqueta."""
    current, set_current = ft.use_state(value)

    def changed(e: ft.Event):
        v = float(e.control.value)
        set_current(v)
        if on_change:
            on_change(v)

    return ft.Column(
        [
            ft.Row([Label(label_text), Display(fmt(current), 18)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Slider(
                value=current,
                min=min,
                max=max,
                divisions=divisions,
                on_change=changed,
                padding=ft.Padding.symmetric(horizontal=0, vertical=8),
            ),
        ],
        spacing=4,
        tight=True,
    )


# 7 · stx.Segmented  (ft.Container · on_click)
@ft.component
def Segmented(
    options: Sequence[Option | str],
    value: str | None = None,
    on_change: Callable[[str], None] | None = None,
):
    """Pista hundida; la opción elegida sube a superficie con sombra de control."""
    opts = _options(options)
    current, set_current = ft.use_state(value if value is not None else opts[0].key)

    def pick(key: str):
        set_current(key)
        if on_change:
            on_change(key)

    def segment(o: Option) -> ft.Container:
        active = o.key == current
        return ft.Container(
            Display(o.label, 15, INK if active else MUTED),
            key=o.key,
            height=40,
            expand=True,
            alignment=ft.Alignment.CENTER,
            bgcolor=SURFACE if active else None,
            border_radius=R_BUTTON - 4,
            shadow=shadow(1) if active else [],
            on_click=lambda _, k=o.key: pick(k),
            animate=ft.Animation(160, ft.AnimationCurve.EASE_OUT),
        )

    return ft.Container(
        ft.Row([segment(o) for o in opts], spacing=4),
        bgcolor=SURFACE_2,
        border_radius=R_BUTTON,
        padding=5,
    )


# 8 · stx.ChipGroup  (stx.Chip en fila)
@ft.component
def ChipGroup(
    options: Sequence[Option | str],
    value: Sequence[str] = (),
    on_change: Callable[[list[str]], None] | None = None,
    multi: bool = True,
):
    """Chips de selección. ``multi=False`` deja uno solo elegido."""
    opts = _options(options)
    chosen, set_chosen = ft.use_state(list(value))

    def toggle(key: str):
        if multi:
            new = [k for k in chosen if k != key] if key in chosen else [*chosen, key]
        else:
            new = [] if key in chosen else [key]
        set_chosen(new)
        if on_change:
            on_change(new)

    return ft.Row(
        [Chip(o.label, o.key in chosen, on_click=lambda _, k=o.key: toggle(k)) for o in opts],
        wrap=True,
        spacing=10,
        run_spacing=10,
    )


# 9 · stx.DarkModeSwitch  (stx.Switch sobre page.theme_mode)
@ft.component
def DarkModeSwitch(
    label_text: str = "Modo oscuro",
    on_change: Callable[[bool], None] | None = None,
):
    """Cambia la página entre los dos temas del estándar."""
    page = ft.context.page
    dark = page.theme_mode == ft.ThemeMode.DARK

    def toggled(value: bool):
        set_dark(page, value)
        if on_change:
            on_change(value)

    return Switch(label_text, dark, on_change=toggled)
