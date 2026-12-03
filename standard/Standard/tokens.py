"""Tokens de diseño del Estándar UI (controles nativos de Flet 1.0.3) y helpers de estilo.

Sin bordes, esquinas redondas y elevación marcada. Una sola familia, Inter: 600 para títulos,
cifras y botones; 400–500 para texto y campos. JetBrains Mono solo para importes, fechas y códigos.

Hay dos paletas (``LIGHT`` índigo y ``DARK`` turquesa) y una sola forma de usarlas: ``setup_page``
convierte cada una en un ``ft.Theme`` completo (``page.theme`` y ``page.dark_theme``). Los controles
nativos (``ft.FilledButton``, ``ft.TextField``, ``ft.Switch``…) toman el estilo de ese tema, y los
componentes del paquete no usan hex sino **roles** del tema (``ACCENT`` es ``ft.Colors.PRIMARY``…).
Por eso cambiar ``page.theme_mode`` recolorea todo sin volver a construir nada en Python.

Material 3 no tiene roles de éxito, aviso ni colores de categoría. El estándar los guarda en los
roles ``*_fixed`` del ``ColorScheme``, que ningún control nativo usa (ver ``color_scheme``).
"""

from __future__ import annotations

from dataclasses import dataclass, fields

import flet as ft


# ─── Paletas ─────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class Palette:
    """Los colores de un modo. Los nombres siguen las variables CSS del mockup."""

    bg: str         # fondo de página
    sf: str         # superficie: tarjetas, menús, diálogos
    sf2: str        # superficie hundida: campos, pistas, botón secundario
    bd: str         # separadores sobre sf2
    tx: str         # texto principal
    tx2: str        # texto secundario
    mu: str         # texto apagado, etiquetas de código
    ac: str         # acento: lo activo y la acción principal
    acs: str        # acento suave: tonal, chip y fila elegidos
    act: str        # texto sobre acento suave
    onac: str       # texto sobre acento
    hero: str       # tarjeta destacada
    onhero: str     # texto sobre la tarjeta destacada
    ok: str         # éxito
    oks: str        # fondo de éxito
    er: str         # error / peligro
    ers: str        # fondo de error
    oner: str       # texto sobre error
    wa: str         # aviso
    was: str        # fondo de aviso
    inv: str        # superficie invertida (snackbar)
    oninv: str      # texto sobre superficie invertida
    invac: str      # acento sobre superficie invertida
    c1: str         # categorías (avatares, departamentos)
    c2: str
    c3: str
    c4: str
    c5: str
    onc1: str       # texto sobre c1 (c2–c5 usan ON_CATEGORY)
    thumb: str      # pulgar del slider
    shadow: str     # sombra de tarjeta (ya con su opacidad)
    shadow_deep: str  # sombra de diálogo y menú


LIGHT = Palette(
    bg="#F4F4FA", sf="#FFFFFF", sf2="#EEEEF6", bd="#E2E2EE",
    tx="#1B1B2B", tx2="#4D4D66", mu="#66667D",
    ac="#3E3AEC", acs="#EEEDFE", act="#2E2AC0", onac="#FFFFFF",
    hero="#3E3AEC", onhero="#FFFFFF",
    ok="#0B7D66", oks="#DDF7F0",
    er="#D10E5C", ers="#FFE4EE", oner="#FFFFFF",
    wa="#B8401C", was="#FFEDE6",
    inv="#1B1B2B", oninv="#F4F4FA", invac="#C79BFF",
    c1="#3E3AEC", c2="#AB53FC", c3="#F241D1", c4="#F92677", c5="#FF7049", onc1="#FFFFFF", thumb="#FFFFFF",
    shadow=ft.Colors.with_opacity(0.12, "#1B1B2B"),
    shadow_deep=ft.Colors.with_opacity(0.28, "#1B1B2B"),
)

DARK = Palette(
    bg="#0E0D1F", sf="#17152E", sf2="#211E3D", bd="#2C2850",
    tx="#ECEBF7", tx2="#B7B4D6", mu="#8E8AB5",
    ac="#78DDD8", acs="#16323A", act="#9FEAE6", onac="#0B1F2A",
    hero="#49419E", onhero="#FFFFFF",
    ok="#8FDEB7", oks="#173328",
    er="#FF7A8A", ers="#3A1828", oner="#2A0A12",
    wa="#FFC27A", was="#3A2A14",
    inv="#ECEBF7", oninv="#17152E", invac="#49419E",
    c1="#8FDEB7", c2="#78DDD8", c3="#5DAAD4", c4="#4F69B5", c5="#7B72D6", onc1="#0B1F2A", thumb="#ECEBF7",
    shadow=ft.Colors.with_opacity(0.55, "#050414"),
    shadow_deep=ft.Colors.with_opacity(0.8, "#000000"),
)


# ─── Roles (lo que usan los componentes) ─────────────────────────────────
C = ft.Colors
BG = C.SURFACE_DIM
SURFACE = C.SURFACE
SURFACE_2 = C.SURFACE_CONTAINER_HIGHEST
LINE = C.OUTLINE_VARIANT
INK = C.ON_SURFACE
INK_2 = C.ON_SURFACE_VARIANT
MUTED = C.OUTLINE
ACCENT = C.PRIMARY
ON_ACCENT = C.ON_PRIMARY
ACCENT_SOFT = C.PRIMARY_CONTAINER
ACCENT_INK = C.ON_PRIMARY_CONTAINER
HERO = C.TERTIARY
ON_HERO = C.ON_TERTIARY
ERROR = C.ERROR
ON_ERROR = C.ON_ERROR
ERROR_SOFT = C.ERROR_CONTAINER
INVERSE = C.INVERSE_SURFACE
ON_INVERSE = C.ON_INVERSE_SURFACE
INVERSE_ACCENT = C.INVERSE_PRIMARY
SHADOW = C.SHADOW
SHADOW_DEEP = C.SCRIM
# Roles «fixed» que el estándar toma prestados (ningún control nativo los pinta)
OK = C.PRIMARY_FIXED
OK_SOFT = C.PRIMARY_FIXED_DIM
WARN = C.SECONDARY_FIXED
WARN_SOFT = C.SECONDARY_FIXED_DIM
CATEGORY = (
    C.TERTIARY_FIXED,
    C.TERTIARY_FIXED_DIM,
    C.ON_PRIMARY_FIXED_VARIANT,
    C.ON_SECONDARY_FIXED_VARIANT,
    C.ON_TERTIARY_FIXED_VARIANT,
)
ON_CATEGORY_1 = C.ON_TERTIARY_FIXED
ON_CATEGORY = "#1A0B2E"  # texto sobre c2–c5: igual en ambos modos


def category(index: int) -> tuple[str, str]:
    """(fondo, texto) de la categoría ``index`` (cíclico, desde 0)."""
    i = index % len(CATEGORY)
    return CATEGORY[i], ON_CATEGORY_1 if i == 0 else ON_CATEGORY


def tint(color: str, opacity: float) -> str:
    """Un rol (o hex) con opacidad: ``tint(ACCENT, .2)``."""
    return ft.Colors.with_opacity(opacity, color)


# ─── Forma ───────────────────────────────────────────────────────────────
R_CARD = 28      # tarjeta de sección
R_BLOCK = 22     # bloque dentro de una tarjeta (destacada, menú)
R_TILE = 20      # tarjeta de cifra, fila de lista
R_BUTTON = 18
R_FIELD = 16
R_ICON = 16      # icono en caja
R_CHECK = 8
PILL = 999
H_CONTROL = 48   # alto de botón y campo

# ─── Tipografía ──────────────────────────────────────────────────────────
SANS = "Inter"
MONO = "JetBrains Mono"
FONTS = {
    SANS: "https://github.com/google/fonts/raw/main/ofl/inter/Inter%5Bopsz,wght%5D.ttf",
    MONO: "https://github.com/google/fonts/raw/main/ofl/jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf",
}

W = ft.FontWeight


# ─── Sombras ─────────────────────────────────────────────────────────────
def _shadow(y: float, blur: float, color: str, spread: float = 0) -> ft.BoxShadow:
    return ft.BoxShadow(offset=ft.Offset(0, y), blur_radius=blur, spread_radius=spread, color=color)


def shadow(level: int = 2) -> list[ft.BoxShadow]:
    """Elevación del estándar: 1 = control, 2 = tarjeta, 3 = diálogo o menú."""
    if level <= 0:
        return []
    if level == 1:
        return [_shadow(1, 2, SHADOW), _shadow(8, 18, SHADOW, -4)]
    if level == 2:
        return [_shadow(4, 10, SHADOW, -2), _shadow(22, 48, SHADOW, -6)]
    return [_shadow(36, 80, SHADOW_DEEP, -8)]


def glow(color: str = ACCENT) -> list[ft.BoxShadow]:
    """Halo de color bajo lo activo (botón principal, chip y casilla elegidos)."""
    return [_shadow(2, 4, tint(color, 0.22)), _shadow(12, 24, tint(color, 0.5), -6)]


def ring(color: str = ACCENT) -> list[ft.BoxShadow]:
    """Anillo de foco de 4 px alrededor de un campo."""
    return [ft.BoxShadow(spread_radius=4, blur_radius=0, color=tint(color, 0.2))]


# ─── Tema ────────────────────────────────────────────────────────────────
def color_scheme(p: Palette) -> ft.ColorScheme:
    """``Palette`` → ``ColorScheme``. Los roles *fixed* guardan éxito, aviso y categorías."""
    return ft.ColorScheme(
        primary=p.ac,
        on_primary=p.onac,
        primary_container=p.acs,
        on_primary_container=p.act,
        secondary=p.ac,
        on_secondary=p.onac,
        secondary_container=p.acs,
        on_secondary_container=p.act,
        tertiary=p.hero,
        on_tertiary=p.onhero,
        tertiary_container=p.acs,
        on_tertiary_container=p.act,
        error=p.er,
        on_error=p.oner,
        error_container=p.ers,
        on_error_container=p.er,
        surface=p.sf,
        on_surface=p.tx,
        on_surface_variant=p.tx2,
        surface_dim=p.bg,
        surface_bright=p.sf,
        surface_container_lowest=p.sf,
        surface_container_low=p.sf,
        surface_container=p.sf,
        surface_container_high=p.sf,
        surface_container_highest=p.sf2,
        surface_tint=ft.Colors.TRANSPARENT,
        outline=p.mu,
        outline_variant=p.bd,
        shadow=p.shadow,
        scrim=p.shadow_deep,
        inverse_surface=p.inv,
        on_inverse_surface=p.oninv,
        inverse_primary=p.invac,
        primary_fixed=p.ok,
        primary_fixed_dim=p.oks,
        secondary_fixed=p.wa,
        secondary_fixed_dim=p.was,
        tertiary_fixed=p.c1,
        tertiary_fixed_dim=p.c2,
        on_primary_fixed_variant=p.c3,
        on_secondary_fixed_variant=p.c4,
        on_tertiary_fixed_variant=p.c5,
        on_tertiary_fixed=p.onc1,
    )


def _style(size: float, weight: ft.FontWeight = W.W_600, color: str | None = None) -> ft.TextStyle:
    return ft.TextStyle(size=size, weight=weight, color=color, font_family=SANS)


def _button(bg: str | None, fg: str | None, padding: float = 22) -> ft.ButtonStyle:
    return ft.ButtonStyle(
        bgcolor=bg,
        color=fg,
        elevation=0,
        shadow_color=ft.Colors.TRANSPARENT,
        side=ft.BorderSide(0, ft.Colors.TRANSPARENT),
        shape=ft.RoundedRectangleBorder(radius=R_BUTTON),
        padding=ft.Padding.symmetric(horizontal=padding, vertical=0),
        text_style=_style(16),
        icon_size=18,
    )


def build_theme(p: Palette) -> ft.Theme:
    """El ``ft.Theme`` completo de un modo: lo que el estándar fija en cada control nativo."""
    states = ft.ControlState
    return ft.Theme(
        font_family=SANS,
        use_material3=True,
        color_scheme=color_scheme(p),
        scaffold_bgcolor=p.bg,
        canvas_color=p.sf,
        card_bgcolor=p.sf,
        divider_color=p.sf2,
        splash_color=ft.Colors.TRANSPARENT,
        hint_color=p.mu,
        visual_density=ft.VisualDensity.STANDARD,
        # Botones: sin bordes; el halo lo añade stx.Button (un tema no admite BoxShadow)
        filled_button_theme=ft.FilledButtonTheme(style=_button(None, None)),  # FilledButton y FilledTonalButton
        button_theme=ft.ButtonTheme(style=_button(p.sf, p.tx)),
        outlined_button_theme=ft.OutlinedButtonTheme(style=_button(p.sf2, p.tx)),
        text_button_theme=ft.TextButtonTheme(style=_button(None, p.ac, padding=14)),
        icon_button_theme=ft.IconButtonTheme(
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=R_BUTTON), icon_size=18),
        ),
        chip_theme=ft.ChipTheme(
            bgcolor=p.sf2,
            selected_color=p.acs,
            check_color=p.act,
            delete_icon_color=p.act,
            shape=ft.StadiumBorder(),
            border_side=ft.BorderSide(0, ft.Colors.TRANSPARENT),
            label_text_style=_style(13, W.W_500),
            padding=ft.Padding.symmetric(horizontal=6, vertical=0),
        ),
        switch_theme=ft.SwitchTheme(
            thumb_color={states.SELECTED: p.onac, states.DEFAULT: p.sf},
            track_color={states.SELECTED: p.ac, states.DEFAULT: p.sf2},
            track_outline_color={states.DEFAULT: ft.Colors.TRANSPARENT},
        ),
        checkbox_theme=ft.CheckboxTheme(
            fill_color={states.SELECTED: p.ac, states.DEFAULT: p.sf2},
            check_color=p.onac,
            border_side=ft.BorderSide(0, ft.Colors.TRANSPARENT),
            shape=ft.RoundedRectangleBorder(radius=6),
        ),
        radio_theme=ft.RadioTheme(fill_color={states.SELECTED: p.ac, states.DEFAULT: p.bd}),
        slider_theme=ft.SliderTheme(
            active_track_color=p.ac,
            inactive_track_color=p.sf2,
            thumb_color=p.thumb,
            track_gap=0,
            overlay_color=tint(p.ac, 0.15),
            track_height=8,
            value_indicator_color=p.inv,
        ),
        progress_indicator_theme=ft.ProgressIndicatorTheme(
            color=p.ac,
            linear_track_color=p.sf2,
            circular_track_color=p.sf2,
            linear_min_height=8,
            border_radius=PILL,
            track_gap=0,
            stop_indicator_radius=0,
            stop_indicator_color=ft.Colors.TRANSPARENT,
        ),
        segmented_button_theme=ft.SegmentedButtonTheme(
            style=ft.ButtonStyle(
                bgcolor={states.SELECTED: p.sf, states.DEFAULT: p.sf2},
                color={states.SELECTED: p.tx, states.DEFAULT: p.mu},
                side=ft.BorderSide(0, ft.Colors.TRANSPARENT),
                shape=ft.RoundedRectangleBorder(radius=R_FIELD),
                text_style=_style(15),
            ),
        ),
        card_theme=ft.CardTheme(
            color=p.sf,
            shadow_color=p.shadow,
            elevation=6,
            shape=ft.RoundedRectangleBorder(radius=R_CARD),
        ),
        list_tile_theme=ft.ListTileTheme(
            shape=ft.RoundedRectangleBorder(radius=R_BUTTON),
            selected_tile_color=p.acs,
            selected_color=p.act,
            text_color=p.tx,
            icon_color=p.mu,
            title_text_style=_style(14, W.W_600, p.tx),
            subtitle_text_style=_style(12, W.W_400, p.tx2),
            content_padding=ft.Padding.symmetric(horizontal=10, vertical=0),
        ),
        divider_theme=ft.DividerTheme(color=p.sf2, thickness=1, space=1),
        data_table_theme=ft.DataTableTheme(
            heading_text_style=_style(12, W.W_500, p.mu),
            data_text_style=_style(14, W.W_400, p.tx),
            data_row_color={states.HOVERED: p.sf2, states.SELECTED: p.sf2},
            divider_thickness=0,
            horizontal_margin=24,
            column_spacing=24,
        ),
        dialog_theme=ft.DialogTheme(
            bgcolor=p.sf,
            shadow_color=p.shadow_deep,
            elevation=24,
            shape=ft.RoundedRectangleBorder(radius=R_CARD),
            title_text_style=_style(24, W.W_600, p.tx),
            content_text_style=_style(14, W.W_400, p.tx2),
            barrier_color=ft.Colors.with_opacity(0.45, "#000000"),
        ),
        snackbar_theme=ft.SnackBarTheme(
            bgcolor=p.inv,
            action_text_color=p.invac,
            content_text_style=_style(14, W.W_500, p.oninv),
            behavior=ft.SnackBarBehavior.FLOATING,
            shape=ft.RoundedRectangleBorder(radius=R_TILE),
            elevation=12,
        ),
        appbar_theme=ft.AppBarTheme(
            bgcolor=p.sf,
            color=p.tx,
            shadow_color=p.shadow,
            elevation=2,
            elevation_on_scroll=4,
            title_text_style=_style(22, W.W_600, p.tx),
            toolbar_height=68,
            center_title=False,
        ),
        navigation_rail_theme=ft.NavigationRailTheme(
            bgcolor=p.sf,
            indicator_color=p.acs,
            selected_label_text_style=_style(11, W.W_600, p.act),
            unselected_label_text_style=_style(11, W.W_500, p.mu),
            label_type=ft.NavigationRailLabelType.ALL,
            min_width=92,
        ),
        navigation_bar_theme=ft.NavigationBarTheme(
            bgcolor=p.sf,
            shadow_color=p.shadow,
            indicator_color=p.acs,
            elevation=0,
            label_text_style={
                states.SELECTED: _style(11, W.W_600, p.act),
                states.DEFAULT: _style(11, W.W_500, p.mu),
            },
        ),
        popup_menu_theme=ft.PopupMenuTheme(
            color=p.sf,
            shadow_color=p.shadow_deep,
            elevation=12,
            shape=ft.RoundedRectangleBorder(radius=R_TILE),
            label_text_style=_style(14, W.W_400, p.tx),
        ),
        dropdown_theme=ft.DropdownTheme(
            text_style=_style(15, W.W_400, p.tx),
            menu_style=ft.MenuStyle(
                bgcolor=p.sf,
                shadow_color=p.shadow_deep,
                elevation=12,
                shape=ft.RoundedRectangleBorder(radius=R_TILE),
                padding=ft.Padding.all(8),
            ),
        ),
        tooltip_theme=ft.TooltipTheme(
            decoration=ft.BoxDecoration(bgcolor=p.inv, border_radius=10),
            text_style=_style(12, W.W_500, p.oninv),
        ),
    )


def setup_page(page: ft.Page, title: str = "Estándar UI", dark: bool = False) -> None:
    """Registra fuentes y los dos temas del estándar. Llamar antes de ``page.render``."""
    page.title = title
    page.fonts = FONTS
    page.padding = 0
    page.scroll = ft.ScrollMode.AUTO
    page.theme = build_theme(LIGHT)
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.dark_theme = build_theme(DARK)
    page.theme_mode = ft.ThemeMode.DARK if dark else ft.ThemeMode.LIGHT
    page.bgcolor = BG


def set_dark(page: ft.Page, dark: bool) -> None:
    """Cambia de modo: los roles del tema recolorean nativos y componentes a la vez."""
    page.theme_mode = ft.ThemeMode.DARK if dark else ft.ThemeMode.LIGHT
    page.update()


# ─── Helpers de texto ────────────────────────────────────────────────────
def Text(
    value: str,
    size: float = 15,
    color: str | None = INK,
    weight: ft.FontWeight = W.W_400,
    **kw,
) -> ft.Text:
    """Cuerpo en Inter."""
    return ft.Text(value, size=size, color=color, weight=weight, font_family=SANS, **kw)


def Display(value: str, size: float = 19, color: str | None = INK, **kw) -> ft.Text:
    """Títulos y cifras: Inter 600 con tracking negativo."""
    return ft.Text(
        value,
        size=size,
        color=color,
        weight=W.W_600,
        font_family=SANS,
        style=ft.TextStyle(letter_spacing=-size * 0.015, height=1.1),
        **kw,
    )


def Mono(value: str, size: float = 13, color: str | None = MUTED, **kw) -> ft.Text:
    """Importes, fechas y códigos."""
    return ft.Text(value, size=size, color=color, weight=W.W_400, font_family=MONO, **kw)


def Label(value: str, color: str = INK_2) -> ft.Text:
    """Etiqueta de campo: 13/500."""
    return Text(value, size=13, color=color, weight=W.W_500)


def CodeTag(value: str, **kw) -> ft.Text:
    """Rótulo mono 11 que nombra el control de Flet («ft.TextField»)."""
    return Mono(value, size=11, color=MUTED, **kw)


def Span(value: str, kind: str = "plain") -> ft.TextSpan:
    """Trozo de un ``ft.Text(spans=...)``: ``plain``, ``strong`` (acento 600) o ``code``."""
    if kind == "strong":
        return ft.TextSpan(value, style=ft.TextStyle(color=ACCENT, weight=W.W_600))
    if kind == "code":
        return ft.TextSpan(
            f" {value} ",
            style=ft.TextStyle(font_family=MONO, size=14, bgcolor=SURFACE_2),
        )
    return ft.TextSpan(value)


def Surface(
    content: ft.Control | None = None,
    *,
    level: int = 2,
    bgcolor: str = SURFACE,
    radius: float = R_CARD,
    padding: ft.PaddingValue = 24,
    **kw,
) -> ft.Container:
    """Superficie sin borde con la elevación del estándar (``level`` 0–3)."""
    return ft.Container(
        content=content,
        bgcolor=bgcolor,
        border_radius=radius,
        padding=padding,
        shadow=shadow(level),
        **kw,
    )


__all__ = [n for n in dir() if not n.startswith("_") and n not in {"annotations", "dataclass", "fields", "ft"}]
