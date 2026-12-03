"""Componentes visuales del Estándar UI.

Envuelven controles nativos de Flet (``ft.FilledButton``, ``ft.Chip``, ``ft.ListTile``, ``ft.DataTable``,
``ft.NavigationRail``…) que ya toman forma y color del tema de ``setup_page``. Lo que un tema no
alcanza se añade aquí: la sombra o el halo (un ``Container`` alrededor), los rótulos y la composición.
Los colores son roles del tema, así que todo cambia de modo sin volver a construirse.

- Bloques: ``Card``, ``StatCard``, ``IconBadge``, ``Avatar``, ``AvatarGroup``, ``Badge``, ``CategoryDot``,
  ``InfoStrip``, ``Swatch``.
- Acciones: ``Button`` (primary / tonal / elevated / secondary / ghost / danger), ``IconButton``, ``Chip``.
- Progreso: ``ProgressBar``, ``ProgressRing``, ``Skeleton``.
- Listas y datos: ``ListItem``, ``DataTable`` + ``TableColumn``.
- Avisos: ``ToastBody`` + ``show_toast``, ``ModalBody`` + ``Modal``.
- Navegación: ``AppBar``, ``NavRail``, ``NavBar`` + ``NavItem``, ``Brand``.

Casi todo es función normal (no ``@ft.component``): ninguno guarda estado, y así ``Card`` y
``StatCard`` aceptan ``col`` dentro de un ``ResponsiveRow``.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Literal

import flet as ft

from .tokens import (
    ACCENT,
    ACCENT_INK,
    ACCENT_SOFT,
    ERROR,
    ERROR_SOFT,
    H_CONTROL,
    HERO,
    INK,
    INK_2,
    INVERSE,
    INVERSE_ACCENT,
    LINE,
    MUTED,
    ON_ACCENT,
    ON_ERROR,
    ON_HERO,
    ON_INVERSE,
    OK,
    OK_SOFT,
    PILL,
    R_BLOCK,
    R_BUTTON,
    R_CARD,
    R_ICON,
    R_TILE,
    SURFACE,
    SURFACE_2,
    WARN,
    WARN_SOFT,
    W,
    category,
    CodeTag,
    Display,
    glow,
    Label,
    Mono,
    shadow,
    Text,
)

Handler = Callable[[ft.Event], Any] | None
Kind = Literal["accent", "ok", "warn", "error", "neutral"]

# (fondo suave, color fuerte) de cada tipo de estado
KINDS: dict[str, tuple[str, str]] = {
    "accent": (ACCENT_SOFT, ACCENT_INK),
    "ok": (OK_SOFT, OK),
    "warn": (WARN_SOFT, WARN),
    "error": (ERROR_SOFT, ERROR),
    "neutral": (SURFACE_2, INK_2),
}


def _noop(_: ft.Event) -> None:
    """Un ``ft.Chip`` sin handler se dibuja como deshabilitado."""


# ─── Bloques ─────────────────────────────────────────────────────────────
# 1 · stx.Card  (ft.Container · sombra de nivel 2)
def Card(
    content: ft.Control | Sequence[ft.Control] | None = None,
    heading: str | None = None,
    tag: str | None = None,
    *,
    padding: ft.PaddingValue = 24,
    spacing: float = 16,
    level: int = 2,
    col: dict | None = None,
    expand: bool | int | None = None,
) -> ft.Container:
    """Tarjeta de sección: título 19/600 y, a la derecha, el rótulo mono del control (``tag``).

    Es una función normal (no ``@ft.component``) para que ``col`` funcione en un ``ResponsiveRow``.
    """
    body: list[ft.Control] = []
    if heading or tag:
        body.append(
            ft.Row(
                [
                    Display(heading or "", 19),
                    ft.Container(CodeTag(tag or "", text_align=ft.TextAlign.RIGHT), expand=True),
                ],
                vertical_alignment=ft.CrossAxisAlignment.START,
                spacing=12,
            )
        )
    if isinstance(content, ft.Control):
        body.append(content)
    elif content:
        body.extend(content)
    return ft.Container(
        content=ft.Column(
            body,
            spacing=spacing,
            tight=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        bgcolor=SURFACE,
        border_radius=R_CARD,
        padding=padding,
        shadow=shadow(level),
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS if padding == 0 else None,
        col=col,
        expand=expand,
    )


# 2 · stx.StatCard  (ft.Container · cifra 24/32)
def StatCard(
    label_text: str,
    value: str,
    kind: Literal["hero", "neutral", "accent", "ok", "warn", "error"] = "neutral",
    caption: str | None = None,
    *,
    col: dict | None = None,
    expand: bool | int | None = None,
) -> ft.Container:
    """Cifra con etiqueta. ``hero`` es la tarjeta destacada (fondo de acento, cifra 32)."""
    if kind == "hero":
        rows = [Text(label_text, 13, ON_HERO, opacity=0.85), Display(value, 32, ON_HERO)]
        if caption:
            rows.append(Text(caption, 12, ON_HERO, opacity=0.85))
        return ft.Container(
            ft.Column(rows, spacing=6, tight=True),
            bgcolor=HERO,
            border_radius=R_BLOCK,
            padding=18,
            shadow=glow(),
            col=col,
            expand=expand,
        )
    color = INK if kind == "neutral" else KINDS[kind][1]
    rows = [Text(label_text, 12, MUTED), Display(value, 24, color)]
    if caption:
        rows.append(Text(caption, 12, INK_2))
    return ft.Container(
        ft.Column(rows, spacing=4, tight=True),
        bgcolor=SURFACE,
        border_radius=R_TILE,
        padding=14,
        shadow=shadow(1),
        col=col,
        expand=expand,
    )


# 3 · stx.IconBadge  (ft.Container · ft.Icon)
def IconBadge(icon: ft.IconData, kind: Kind = "accent", size: float = 44) -> ft.Container:
    """Icono en caja redondeada con el fondo suave de su tipo."""
    bg, fg = KINDS[kind]
    return ft.Container(
        ft.Icon(icon, size=size * 0.45, color=fg),
        width=size,
        height=size,
        bgcolor=bg,
        border_radius=R_ICON if size < 48 else R_BUTTON,
        alignment=ft.Alignment.CENTER,
    )


# 4 · stx.Avatar  (ft.CircleAvatar)
def Avatar(initials: str, index: int = 0, size: float = 44, ring: bool = False) -> ft.Control:
    """Iniciales sobre un color de categoría. ``ring`` lo rodea de superficie (para solaparlos)."""
    bg, fg = category(index)
    avatar = ft.CircleAvatar(
        content=Display(initials, size * 0.36, fg),
        bgcolor=bg,
        radius=size / 2,
    )
    if not ring:
        return avatar
    return ft.Container(avatar, border=ft.Border.all(3, SURFACE), shape=ft.BoxShape.CIRCLE)


# 5 · stx.AvatarGroup  (ft.Stack de Avatar solapados)
def AvatarGroup(
    people: Sequence[str],
    caption: str | None = None,
    size: float = 44,
    overlap: float = 10,
) -> ft.Row:
    """Avatares solapados (``people`` son iniciales) y un texto opcional al lado."""
    step = size - overlap
    stack = ft.Stack(
        [ft.Container(Avatar(p, i, size, ring=True), left=i * step) for i, p in enumerate(people)],
        width=step * (len(people) - 1) + size + 6,
        height=size + 6,
    )
    row: list[ft.Control] = [stack]
    if caption:
        row.append(Text(caption, 13, INK_2))
    return ft.Row(row, spacing=12, vertical_alignment=ft.CrossAxisAlignment.CENTER)


# 6 · stx.Badge  (ft.Container · píldora de estado)
def Badge(label_text: str, kind: Kind = "ok", dot: bool = True) -> ft.Container:
    """Estado en píldora: «Disponible», «Bajo mínimo», «Sin stock»."""
    bg, fg = KINDS[kind]
    parts: list[ft.Control] = []
    if dot:
        parts.append(ft.Container(width=6, height=6, bgcolor=fg, border_radius=PILL))
    parts.append(Text(label_text, 12, fg, W.W_500))
    return ft.Container(
        ft.Row(parts, spacing=6, tight=True, vertical_alignment=ft.CrossAxisAlignment.CENTER),
        bgcolor=bg,
        border_radius=PILL,
        padding=ft.Padding.symmetric(horizontal=11, vertical=5),
    )


# 7 · stx.CategoryDot  (cuadradito de color + texto)
def CategoryDot(label_text: str, index: int = 0) -> ft.Row:
    """Etiqueta de categoría con su color (departamento de un producto)."""
    return ft.Row(
        [
            ft.Container(width=8, height=8, bgcolor=category(index)[0], border_radius=3),
            Text(label_text, 13, INK_2),
        ],
        spacing=6,
        tight=True,
    )


# 8 · stx.InfoStrip  (ft.Container · ft.VerticalDivider)
def InfoStrip(items: Sequence[str]) -> ft.Container:
    """Resumen en una franja hundida, separado por divisores verticales."""
    parts: list[ft.Control] = []
    for i, item in enumerate(items):
        if i:
            parts.append(ft.Container(ft.VerticalDivider(width=1, thickness=1, color=LINE), height=20))
        parts.append(Text(item, 13, INK_2))
    return ft.Container(
        ft.Row(parts, spacing=12, wrap=True, run_spacing=8),
        bgcolor=SURFACE_2,
        border_radius=R_BLOCK,
        padding=ft.Padding.symmetric(horizontal=18, vertical=14),
    )


# 9 · stx.Swatch  (muestra de color)
def Swatch(color: str, size: float = 40) -> ft.Container:
    return ft.Container(width=size, height=size, bgcolor=color, border_radius=14, shadow=shadow(1))


# ─── Acciones ────────────────────────────────────────────────────────────
ButtonVariant = Literal["primary", "tonal", "elevated", "secondary", "ghost", "danger"]


# 10 · stx.Button  (FilledButton · FilledTonalButton · Button · OutlinedButton · TextButton)
def Button(
    label_text: str,
    variant: ButtonVariant = "primary",
    on_click: Handler = None,
    icon: ft.IconData | None = None,
    disabled: bool = False,
    expand: bool | int | None = None,
    height: float = H_CONTROL,
) -> ft.Container:
    """Botón nativo con el estilo del tema y su sombra.

    - ``primary``: ``ft.FilledButton`` con halo de acento.
    - ``tonal``: ``ft.FilledTonalButton`` (acento suave).
    - ``elevated``: ``ft.Button`` sobre superficie, sombra de tarjeta.
    - ``secondary``: ``ft.OutlinedButton`` convertido en superficie hundida, sin borde.
    - ``ghost``: ``ft.TextButton`` en color de acento.
    - ``danger``: ``ft.FilledButton`` en rojo con halo rojo.
    """
    kw: dict[str, Any] = dict(content=label_text, icon=icon, on_click=on_click, disabled=disabled, height=height)
    if variant == "primary":
        native, halo = ft.FilledButton(**kw), glow()
    elif variant == "danger":
        native = ft.FilledButton(
            **kw,
            style=ft.ButtonStyle(bgcolor=ERROR, color=ON_ERROR, padding=ft.Padding.symmetric(horizontal=20)),
        )
        halo = glow(ERROR)
    elif variant == "tonal":
        native, halo = ft.FilledTonalButton(**kw), shadow(1)
    elif variant == "elevated":
        native, halo = ft.Button(**kw, elevation=0), shadow(2)
    elif variant == "secondary":
        native, halo = ft.OutlinedButton(**kw), []
    else:
        native, halo = ft.TextButton(**kw), []
    return ft.Container(
        native,
        border_radius=R_BUTTON,
        shadow=[] if disabled else halo,
        expand=expand,
    )


# 11 · stx.IconButton  (ft.IconButton)
def IconButton(
    icon: ft.IconData,
    variant: Literal["filled", "tonal", "plain"] = "filled",
    on_click: Handler = None,
    tooltip: str | None = None,
    size: float = H_CONTROL,
) -> ft.Container:
    """Botón cuadrado de solo icono: ``filled`` (con halo), ``tonal`` o ``plain``."""
    bg, fg, halo = {
        "filled": (ACCENT, ON_ACCENT, glow()),
        "tonal": (ACCENT_SOFT, ACCENT_INK, shadow(1)),
        "plain": (None, MUTED, []),
    }[variant]
    return ft.Container(
        ft.IconButton(
            icon,
            icon_color=fg,
            bgcolor=bg,
            icon_size=18,
            tooltip=tooltip,
            on_click=on_click,
            width=size,
            height=size,
            style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=R_BUTTON)),
        ),
        border_radius=R_BUTTON,
        shadow=halo,
    )


# 12 · stx.Chip  (ft.Chip)
def Chip(
    label_text: str,
    selected: bool = False,
    on_click: Handler = None,
    on_delete: Handler = None,
) -> ft.Container:
    """Chip en píldora. Elegido: acento con halo y ✓. Con ``on_delete``: acento suave y ×."""
    if on_delete:
        bg, fg = ACCENT_SOFT, ACCENT_INK
    elif selected:
        bg, fg = ACCENT, ON_ACCENT
    else:
        bg, fg = SURFACE_2, INK_2
    chip = ft.Chip(
        label=Text(label_text, 13, fg, W.W_500),
        selected=selected and not on_delete,
        selected_color=ACCENT,
        bgcolor=bg,
        check_color=ON_ACCENT,
        show_checkmark=True,
        on_select=(on_click or _noop) if not on_delete else None,
        on_click=_noop if on_delete else None,
        on_delete=on_delete,
        delete_icon=ft.Container(
            ft.Icon(ft.Icons.CLOSE_ROUNDED, size=12, color=ACCENT_INK),
            width=20,
            height=20,
            bgcolor=SURFACE,
            border_radius=PILL,
            alignment=ft.Alignment.CENTER,
        ),
        delete_icon_color=ACCENT_INK,
        shape=ft.StadiumBorder(),
        border_side=ft.BorderSide(0, ft.Colors.TRANSPARENT),
    )
    return ft.Container(chip, border_radius=PILL, shadow=glow() if selected and not on_delete else [])


# ─── Progreso ────────────────────────────────────────────────────────────
# 13 · stx.ProgressBar  (ft.ProgressBar)
def ProgressBar(
    value: float | None,
    label_text: str | None = None,
    detail: str | None = None,
    expand: bool | int | None = None,
) -> ft.Column:
    """Barra de 8 px en píldora con etiqueta a la izquierda y detalle mono a la derecha."""
    rows: list[ft.Control] = []
    if label_text or detail:
        rows.append(
            ft.Row(
                [Label(label_text or ""), Mono(detail or "", 13)],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            )
        )
    rows.append(ft.ProgressBar(value=value, bar_height=8, border_radius=PILL))
    return ft.Column(rows, spacing=8, tight=True, expand=expand)


# 14 · stx.ProgressRing  (ft.ProgressRing · porcentaje en el centro)
def ProgressRing(value: float | None, size: float = 64, stroke: float = 7, show_label: bool = True) -> ft.Stack:
    """Anillo de progreso; con ``show_label`` muestra el porcentaje dentro."""
    ring = ft.ProgressRing(
        value=value,
        stroke_width=stroke,
        width=size,
        height=size,
        stroke_cap=ft.StrokeCap.ROUND,
    )
    layers: list[ft.Control] = [ring]
    if show_label and value is not None:
        layers.append(
            ft.Container(Display(f"{round(value * 100)}%", 15), alignment=ft.Alignment.CENTER, width=size, height=size)
        )
    return ft.Stack(layers, width=size, height=size)


# 15 · stx.Skeleton  (ft.Shimmer)
def Skeleton(widths: Sequence[float] = (0.6, 0.9, 0.75), height: float = 14) -> ft.Shimmer:
    """Líneas de carga con brillo; ``widths`` son fracciones del ancho disponible."""
    def line(fraction: float) -> ft.Row:
        filled = max(1, round(fraction * 100))
        return ft.Row(
            [
                ft.Container(height=height, bgcolor=SURFACE_2, border_radius=8, expand=filled),
                ft.Container(height=height, expand=max(1, 100 - filled)),
            ],
            spacing=0,
        )

    return ft.Shimmer(
        content=ft.Column([line(w) for w in widths], spacing=8, tight=True),
        base_color=SURFACE_2,
        highlight_color=LINE,
    )


# ─── Listas y datos ──────────────────────────────────────────────────────
# 16 · stx.ListItem  (ft.ListTile)
def ListItem(
    title: str,
    subtitle: str | None = None,
    initial: str | None = None,
    index: int = 0,
    selected: bool = False,
    on_click: Handler = None,
    key: Any = None,
) -> ft.ListTile:
    """Fila de lista: inicial sobre color de categoría, título 14/600, subtítulo y chevron."""
    bg, fg = category(index)
    leading = None
    if initial:
        leading = ft.Container(
            Display(initial, 16, fg),
            width=40,
            height=40,
            bgcolor=bg,
            border_radius=14,
            alignment=ft.Alignment.CENTER,
        )
    return ft.ListTile(
        title=Text(title, 14, INK, W.W_600),
        subtitle=Text(subtitle, 12, INK_2) if subtitle else None,
        leading=leading,
        trailing=ft.Icon(ft.Icons.CHEVRON_RIGHT_ROUNDED, size=18, color=ACCENT_INK if selected else MUTED),
        selected=selected,
        on_click=on_click,
        content_padding=ft.Padding.symmetric(horizontal=10, vertical=4),
        key=key,
    )


@dataclass
class TableColumn:
    """Columna de ``DataTable``. ``mono`` pinta la celda en JetBrains Mono (códigos, cifras)."""

    key: str
    label: str = ""
    numeric: bool = False
    mono: bool = False

    def __post_init__(self):
        self.label = self.label or self.key


# 17 · stx.DataTable  (ft.DataTable)
def DataTable(
    columns: Sequence[TableColumn],
    rows: Sequence[Mapping[str, Any]],
    selected: int | None = None,
    on_select: Callable[[int], None] | None = None,
    expand: bool | int | None = None,
) -> ft.DataTable:
    """Tabla nativa sin líneas: cabecera 12/500 apagada; la fila elegida se pinta hundida.

    Cada fila es un dict ``{columna: valor}``; un valor puede ser texto o un control.
    """
    def cell(column: TableColumn, value: Any) -> ft.DataCell:
        if not isinstance(value, str) and not isinstance(value, (int, float)):
            return ft.DataCell(value)
        value = str(value)
        if column.mono:
            return ft.DataCell(Mono(value, 13, INK_2 if not column.numeric else INK, no_wrap=True))
        return ft.DataCell(Text(value, 14, no_wrap=True))

    table = ft.DataTable(
        columns=[ft.DataColumn(Text(c.label, 12, MUTED, W.W_500), numeric=c.numeric) for c in columns],
        rows=[
            ft.DataRow(
                cells=[cell(c, row.get(c.key, "")) for c in columns],
                selected=i == selected,
                on_select_change=(lambda e, i=i: on_select(i)) if on_select else None,
            )
            for i, row in enumerate(rows)
        ],
        show_checkbox_column=False,
        divider_thickness=0,
        horizontal_lines=ft.BorderSide(0, ft.Colors.TRANSPARENT),
        heading_row_height=40,
        data_row_min_height=44,
        data_row_max_height=44,
        horizontal_margin=24,
        column_spacing=28,
        expand=expand,
    )
    return table


# ─── Avisos ──────────────────────────────────────────────────────────────
# 18 · stx.ToastBody  (ft.Container invertido) · stx.show_toast  (ft.SnackBar)
def ToastBody(
    message: str,
    action: str | None = None,
    on_action: Handler = None,
    icon: ft.IconData = ft.Icons.CHECK_ROUNDED,
) -> ft.Container:
    """El aviso dibujado en línea (para mostrarlo dentro de una vista o maqueta)."""
    parts: list[ft.Control] = [
        ft.Icon(icon, size=18, color=INVERSE_ACCENT),
        ft.Container(Text(message, 14, ON_INVERSE, W.W_500), expand=True),
    ]
    if action:
        parts.append(
            ft.TextButton(
                action,
                on_click=on_action,
                style=ft.ButtonStyle(color=INVERSE_ACCENT, padding=ft.Padding.symmetric(horizontal=6)),
            )
        )
    return ft.Container(
        ft.Row(parts, spacing=12, vertical_alignment=ft.CrossAxisAlignment.CENTER),
        bgcolor=INVERSE,
        border_radius=R_TILE,
        padding=ft.Padding.only(left=16, right=8, top=8, bottom=8),
        shadow=shadow(3),
    )


def show_toast(
    page: ft.Page,
    message: str,
    action: str | None = None,
    on_action: Handler = None,
    icon: ft.IconData = ft.Icons.CHECK_ROUNDED,
    duration: int = 4000,
) -> ft.SnackBar:
    """Abre un ``ft.SnackBar`` flotante con el estilo del tema. Sirve desde cualquier handler."""
    bar = ft.SnackBar(
        content=ft.Row(
            [ft.Icon(icon, size=18, color=INVERSE_ACCENT), Text(message, 14, ON_INVERSE, W.W_500)],
            spacing=12,
        ),
        action=action,
        on_action=on_action,
        duration=duration,
        width=420,
    )
    page.show_dialog(bar)
    return bar


# 19 · stx.ModalBody  (ft.Column) · stx.Modal  (ft.AlertDialog)
def ModalBody(
    heading: str,
    message: str,
    icon: ft.IconData | None = None,
    kind: Kind = "error",
    actions: Sequence[ft.Control] = (),
    tag: str | None = None,
) -> ft.Column:
    """El contenido del diálogo: icono en caja, título 24, mensaje y acciones a la derecha."""
    top: list[ft.Control] = []
    if icon:
        top.append(IconBadge(icon, kind, 48))
    if tag:
        top.append(ft.Container(CodeTag(tag, text_align=ft.TextAlign.RIGHT), expand=True))
    rows: list[ft.Control] = []
    if top:
        rows.append(ft.Row(top, vertical_alignment=ft.CrossAxisAlignment.CENTER))
    rows += [Display(heading, 24), Text(message, 14, INK_2, style=ft.TextStyle(height=1.55))]
    if actions:
        rows.append(ft.Row(list(actions), alignment=ft.MainAxisAlignment.END, spacing=10))
    return ft.Column(rows, spacing=16, tight=True)


def Modal(
    heading: str,
    message: str,
    actions: Sequence[ft.Control] = (),
    icon: ft.IconData | None = None,
    kind: Kind = "error",
    on_dismiss: Handler = None,
    width: float = 380,
) -> ft.AlertDialog:
    """``ft.AlertDialog`` con ``ModalBody`` dentro. Ábrelo con ``ft.use_dialog`` o ``page.show_dialog``."""
    return ft.AlertDialog(
        content=ft.Container(ModalBody(heading, message, icon, kind, actions), width=width),
        content_padding=24,
        on_dismiss=on_dismiss,
    )


# ─── Navegación ──────────────────────────────────────────────────────────
@dataclass
class NavItem:
    key: str
    label: str
    icon: ft.IconData
    selected_icon: ft.IconData | None = None


# 20 · stx.Brand  (logotipo en caja de acento)
def Brand(letter: str = "o", size: float = 44) -> ft.Container:
    return ft.Container(
        Display(letter, 20, ON_ACCENT),
        width=size,
        height=size,
        bgcolor=ACCENT,
        border_radius=R_ICON,
        alignment=ft.Alignment.CENTER,
        shadow=glow(),
    )


# 21 · stx.AppBar  (ft.AppBar)
def AppBar(
    title: str,
    actions: Sequence[ft.Control] = (),
    leading: ft.Control | None = None,
) -> ft.AppBar:
    """Barra superior sobre superficie, título 22/600 a la izquierda."""
    return ft.AppBar(
        title=Display(title, 22),
        actions=list(actions),
        leading=leading,
        actions_padding=ft.Padding.only(right=16),
        automatically_imply_leading=False,
    )


# 22 · stx.NavRail  (ft.NavigationRail)
def NavRail(
    items: Sequence[NavItem],
    value: str,
    on_change: Callable[[str], None] | None = None,
    leading: ft.Control | None = None,
) -> ft.NavigationRail:
    """Riel lateral: indicador en píldora de acento suave, etiquetas 11 siempre visibles."""
    keys = [i.key for i in items]
    return ft.NavigationRail(
        destinations=[
            ft.NavigationRailDestination(
                icon=i.icon,
                selected_icon=i.selected_icon or i.icon,
                label=i.label,
            )
            for i in items
        ],
        selected_index=keys.index(value) if value in keys else None,
        leading=ft.Container(leading, padding=ft.Padding.only(bottom=8)) if leading else None,
        on_change=(lambda e: on_change(keys[e.control.selected_index])) if on_change else None,
    )


# 23 · stx.NavBar  (ft.NavigationBar)
def NavBar(
    items: Sequence[NavItem],
    value: str,
    on_change: Callable[[str], None] | None = None,
) -> ft.Container:
    """Barra inferior (móvil) en bloque redondeado con sombra de tarjeta."""
    keys = [i.key for i in items]
    bar = ft.NavigationBar(
        destinations=[
            ft.NavigationBarDestination(icon=i.icon, selected_icon=i.selected_icon or i.icon, label=i.label)
            for i in items
        ],
        selected_index=keys.index(value) if value in keys else 0,
        on_change=(lambda e: on_change(keys[e.control.selected_index])) if on_change else None,
        height=76,
    )
    return ft.Container(
        bar,
        border_radius=26,
        shadow=shadow(2),
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
    )
