"""«Estándar · controles nativos Flet 1.0.3»: el tablero del mockup, vivo, en claro y oscuro.

    cd standard && python3 StandardGallery/standard_components.py

El interruptor «Modo oscuro» (tarjeta Selección) cambia toda la página entre los dos temas.
"""

import re
import sys
from pathlib import Path

# standard/ al path: la galería importa el paquete hermano (Standard) desde cualquier carpeta.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import flet as ft

import Standard as stx

WIDE = {"xs": 12, "lg": 8}
NARROW = {"xs": 12, "md": 6, "lg": 4}

CONTEOS = {"Plomería": 214, "Electricidad": 338, "Herramientas manuales": 401, "Abrasivos y corte": 227}
DEPARTAMENTOS = list(CONTEOS)
CHIPS = ["Plomería", "Electricidad", "Fijación"]
RECETAS = [
    ("Pollo al limón", "8 ingredientes · 45 min", 0),
    ("Sopa de tortilla", "11 ingredientes · 30 min", 2),
    ("Enchiladas verdes", "9 ingredientes · 50 min", 4),
]
ESTADOS = {"Disponible": "ok", "Bajo mínimo": "warn", "Sin stock": "error"}
PRODUCTOS = [
    ("TRP-10442", 'Llave stillson 14"', "Herramientas", 0, 24, "Disponible"),
    ("TRP-21810", 'Cinta teflón ½"', "Plomería", 1, 3, "Bajo mínimo"),
    ("TRP-30217", "Cable THW cal. 12", "Electricidad", 2, 0, "Sin stock"),
    ("TRP-40933", 'Disco de corte 4½"', "Abrasivos", 3, 57, "Disponible"),
]
COLUMNAS = [
    stx.TableColumn("codigo", "Código", mono=True),
    stx.TableColumn("producto", "Producto"),
    stx.TableColumn("depto", "Departamento"),
    stx.TableColumn("existencia", "Existencia", numeric=True, mono=True),
    stx.TableColumn("estado", "Estado"),
]
RIEL = [
    stx.NavItem("resumen", "Resumen", ft.Icons.DASHBOARD_OUTLINED, ft.Icons.DASHBOARD_ROUNDED),
    stx.NavItem("catalogo", "Catálogo", ft.Icons.NOTES_ROUNDED),
    stx.NavItem("reposicion", "Reposición", ft.Icons.WARNING_AMBER_ROUNDED),
]
BARRA = [
    stx.NavItem("inicio", "Inicio", ft.Icons.HOME_OUTLINED, ft.Icons.HOME_ROUNDED),
    stx.NavItem("tareas", "Tareas", ft.Icons.NOTES_ROUNDED),
    stx.NavItem("ajustes", "Ajustes", ft.Icons.TUNE_ROUNDED),
]


def fecha_valida(valor: str) -> str | None:
    """Error de formato AAAA-MM-DD (mes 01–12, día 01–31), o ``None``."""
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", valor.strip())
    if not m or not (1 <= int(m[2]) <= 12 and 1 <= int(m[3]) <= 31):
        return "Usa el formato AAAA-MM-DD"
    return None


def importe_valido(valor: str) -> str | None:
    if not re.fullmatch(r"\d{1,3}(,\d{3})*(\.\d{1,2})?|\d+(\.\d{1,2})?", valor.strip()):
        return "Máximo dos decimales"
    return None


def caption(value: str) -> ft.Text:
    return stx.CodeTag(value)


# ─── Zonas del tablero ───────────────────────────────────────────────────
def Encabezado(dark: bool) -> ft.Control:
    return ft.ResponsiveRow(
        [
            ft.Column(
                [
                    stx.Mono("ESTÁNDAR · CONTROLES NATIVOS FLET 1.0.3", 12, stx.ACCENT),
                    stx.Display(f"Inter · {'Oscuro' if dark else 'Claro'}", 48),
                    stx.Text(
                        "Los 35 controles visuales que el repo usa hoy, con un solo estilo: sin bordes, esquinas "
                        "redondas, elevación marcada. Una sola familia, Inter: 600 para títulos, cifras y botones; "
                        "400–500 para texto y campos. Mono solo para importes, fechas y códigos.",
                        15,
                        stx.INK_2,
                    ),
                ],
                spacing=10,
                col={"xs": 12, "lg": 8},
            ),
            ft.Row(
                [stx.Swatch(c) for c in stx.CATEGORY],
                spacing=8,
                alignment=ft.MainAxisAlignment.END,
                col={"xs": 12, "lg": 4},
            ),
        ],
        vertical_alignment=ft.CrossAxisAlignment.END,
    )


def Tipografia() -> ft.Container:
    return stx.Card(
        ft.ResponsiveRow(
            [
                ft.Column(
                    [
                        stx.Display("Tu inventario, en perspectiva", 44),
                        stx.Display("Título de sección", 26, stx.INK_2),
                        stx.Display("Subtítulo de tarjeta", 19),
                    ],
                    spacing=6,
                    col={"xs": 12, "md": 7},
                ),
                ft.Column(
                    [
                        stx.Text(
                            "Cuerpo en Inter 15: explora existencias, identifica faltantes y conoce el valor "
                            "de tu catálogo.",
                            15,
                            stx.INK_2,
                        ),
                        ft.Text(
                            spans=[
                                stx.Span("Texto con "),
                                stx.Span("TextSpan", "strong"),
                                stx.Span(" resaltado y "),
                                stx.Span("código", "code"),
                                stx.Span("."),
                            ],
                            size=15,
                            color=stx.INK,
                            font_family=stx.SANS,
                        ),
                        stx.Mono("$186,925.94 · 2026-11-25 · SKU-00418"),
                    ],
                    spacing=10,
                    col={"xs": 12, "md": 5},
                ),
            ],
            vertical_alignment=ft.CrossAxisAlignment.END,
            spacing=24,
        ),
        heading="Tipografía",
        tag="ft.Text · ft.TextSpan · ft.TextStyle",
        col=WIDE,
    )


def IconosAvatar() -> ft.Container:
    return stx.Card(
        [
            ft.Row(
                [
                    stx.IconBadge(ft.Icons.ACCOUNT_BALANCE_WALLET_OUTLINED, "accent"),
                    stx.IconBadge(ft.Icons.NORTH_EAST_ROUNDED, "ok"),
                    stx.IconBadge(ft.Icons.SOUTH_EAST_ROUNDED, "error"),
                    stx.IconBadge(ft.Icons.WARNING_AMBER_ROUNDED, "warn"),
                ],
                spacing=10,
                wrap=True,
            ),
            stx.AvatarGroup(["UR", "DF", "MA"], "3 perfiles activos"),
        ],
        heading="Iconos y avatar",
        tag="ft.Icon · ft.CircleAvatar",
        col=NARROW,
    )


def Botones(avisar, pedir_borrado) -> ft.Container:
    def columna(*controls: ft.Control) -> ft.Column:
        return ft.Column(list(controls), spacing=10, col={"xs": 12, "sm": 4})

    return stx.Card(
        ft.ResponsiveRow(
            [
                columna(
                    caption("FilledButton"),
                    stx.Button("Registrar", icon=ft.Icons.ADD, on_click=lambda _: avisar("Movimiento registrado")),
                    caption("FilledTonalButton"),
                    stx.Button("Exportar CSV", "tonal", on_click=lambda _: avisar("CSV exportado")),
                ),
                columna(
                    caption("Button (elevado)"),
                    stx.Button("Cargar Excel", "elevated", on_click=lambda _: avisar("Excel cargado")),
                    caption("OutlinedButton → superficie"),
                    stx.Button("Restablecer", "secondary", on_click=lambda _: avisar("Filtros restablecidos")),
                ),
                columna(
                    caption("TextButton · peligro"),
                    ft.Row(
                        [
                            stx.Button("Ver todos", "ghost", on_click=lambda _: avisar("Mostrando todo")),
                            stx.Button("Eliminar", "danger", on_click=lambda _: pedir_borrado()),
                        ],
                        spacing=8,
                        wrap=True,
                    ),
                    caption("IconButton · filled / tonal / plano"),
                    ft.Row(
                        [
                            stx.IconButton(ft.Icons.ADD, "filled", lambda _: avisar("Agregar"), "Agregar"),
                            stx.IconButton(ft.Icons.EDIT_OUTLINED, "tonal", lambda _: avisar("Editar"), "Editar"),
                            stx.IconButton(ft.Icons.DELETE_OUTLINE, "plain", lambda _: pedir_borrado(), "Eliminar"),
                        ],
                        spacing=10,
                    ),
                ),
            ],
            spacing=20,
        ),
        heading="Botones",
        tag="ft.Button · FilledButton · FilledTonalButton · OutlinedButton · TextButton · IconButton",
        col=WIDE,
    )


def Chips(etiqueta_extra: bool, quitar_extra) -> ft.Container:
    filtros: list[ft.Control] = [stx.ChipGroup(CHIPS, ["Plomería"])]
    if etiqueta_extra:
        filtros.append(stx.Chip("Gas y soldadura", on_delete=lambda _: quitar_extra()))
    return stx.Card(
        [
            ft.Column(filtros, spacing=10),
            ft.Row(
                [stx.Badge(label, kind) for label, kind in ESTADOS.items()],
                spacing=8,
                wrap=True,
            ),
        ],
        heading="Chips",
        tag="ft.Chip",
        col=NARROW,
    )


def Campos() -> ft.Container:
    return stx.Card(
        [
            stx.Input("Concepto", "Pago de cliente"),
            stx.Input(
                "Importe",
                "12,000.00",
                prefix="$",
                helper="Máximo dos decimales",
                validate=importe_valido,
                monospace=True,
            ),
            stx.Input("Fecha", "2026-13-40", validate=fecha_valida, monospace=True),
        ],
        heading="Campos de texto",
        tag="ft.TextField",
        col=NARROW,
    )


def Desplegable(departamento: str, elegir) -> ft.Container:
    return stx.Card(
        [
            stx.Select("Departamento", DEPARTAMENTOS, departamento, on_change=elegir),
            stx.InfoStrip([departamento, f"{CONTEOS[departamento]} productos"]),
        ],
        heading="Desplegable",
        tag="ft.Dropdown · ft.DropdownOption",
        col=NARROW,
    )


def Seleccion(al_cambiar_modo) -> ft.Container:
    return stx.Card(
        [
            stx.DarkModeSwitch(on_change=al_cambiar_modo),
            stx.Switch("Notificaciones", False),
            ft.Divider(),
            ft.Column(
                [stx.Checkbox("Incluir recurrentes", True), stx.Checkbox("Exportar con decimales", False)],
                spacing=0,
            ),
            ft.Divider(),
            stx.Radio([stx.Option("gasto", "Gasto"), stx.Option("ingreso", "Ingreso")], "gasto"),
        ],
        heading="Selección",
        tag="ft.Checkbox · ft.Radio · ft.Switch",
        spacing=12,
        col=NARROW,
    )


def Rango(minimo: float, set_minimo) -> ft.Container:
    return stx.Card(
        [
            stx.Slider("Stock mínimo", minimo, 0, 100, on_change=set_minimo),
            stx.Segmented(["Todos", "Ingresos", "Gastos"], "Todos"),
        ],
        heading="Rango y segmentos",
        tag="ft.Slider · ft.SegmentedButton",
        col=NARROW,
    )


def Progreso(avance: float) -> ft.Container:
    hechos = round(1180 * avance)
    return stx.Card(
        [
            ft.Row(
                [
                    stx.ProgressRing(avance),
                    stx.ProgressBar(avance, "Importando Excel", f"{hechos:,} / 1,180", expand=True),
                ],
                spacing=18,
            ),
            stx.Skeleton(),
        ],
        heading="Progreso",
        tag="ft.ProgressBar · ProgressRing · Shimmer",
        col=NARROW,
    )


def Tarjetas(minimo: float) -> ft.Container:
    faltan = sum(max(0, round(minimo) - p[4]) for p in PRODUCTOS)
    return stx.Card(
        [
            stx.StatCard("Valor a precio de venta", "$186,925.94", "hero", "1,180 productos en catálogo"),
            ft.Row(
                [
                    stx.StatCard("Requieren atención", "513", "warn", expand=True),
                    stx.StatCard("Faltante al mínimo", f"{faltan:,}", "error", expand=True),
                ],
                spacing=12,
            ),
        ],
        heading="Tarjetas",
        tag="ft.Card · ft.Container",
        col=NARROW,
    )


def Listas(elegida: int, elegir) -> ft.Container:
    filas: list[ft.Control] = []
    for i, (titulo, sub, color) in enumerate(RECETAS):
        if i:
            filas.append(ft.Divider(leading_indent=12, trailing_indent=12))
        filas.append(
            stx.ListItem(
                titulo,
                sub,
                titulo[0],
                color,
                selected=i == elegida,
                on_click=lambda _, i=i: elegir(i),
                key=titulo,
            )
        )
    return stx.Card(
        ft.Column(filas, spacing=4),
        heading="Listas",
        tag="ft.ListTile · ft.Divider",
        col=NARROW,
    )


def Tabla(fila: int | None, elegir) -> ft.Container:
    filas = [
        {
            "codigo": codigo,
            "producto": producto,
            "depto": stx.CategoryDot(depto, color),
            "existencia": existencia,
            "estado": stx.Badge(estado, ESTADOS[estado], dot=False),
        }
        for codigo, producto, depto, color, existencia, estado in PRODUCTOS
    ]
    return stx.Card(
        [
            ft.Container(
                ft.Row(
                    [
                        stx.Display("Tabla de datos", 19),
                        ft.Container(
                            stx.CodeTag(
                                "ft.DataTable · DataColumn · DataRow · DataCell",
                                text_align=ft.TextAlign.RIGHT,
                            ),
                            expand=True,
                        ),
                    ]
                ),
                padding=ft.Padding.only(left=24, right=24, top=22),
            ),
            ft.Container(stx.DataTable(COLUMNAS, filas, fila, elegir), padding=ft.Padding.only(bottom=12)),
        ],
        padding=0,
        spacing=8,
        col=WIDE,
    )


def Dialogo(pedir_borrado, avisar) -> ft.Container:
    return stx.Card(
        stx.ModalBody(
            "¿Eliminar receta?",
            "«Pollo al limón» y sus 8 ingredientes se borrarán. No se puede deshacer.",
            ft.Icons.DELETE_OUTLINE,
            "error",
            [
                stx.Button("Cancelar", "secondary", on_click=lambda _: avisar("Nada se borró"), height=46),
                stx.Button("Eliminar", "danger", on_click=lambda _: pedir_borrado(), height=46),
            ],
            tag="ft.AlertDialog",
        ),
        level=3,
        col=NARROW,
    )


def Navegacion(seccion: str, set_seccion, pestana: str, set_pestana, avisar) -> ft.Container:
    titulo = next(i.label for i in RIEL if i.key == seccion)
    vista = ft.Container(
        ft.Row(
            [
                stx.NavRail(RIEL, seccion, set_seccion, leading=stx.Brand("o")),
                ft.Column(
                    [
                        stx.AppBar(
                            titulo,
                            [
                                ft.Row(
                                    [
                                        stx.IconButton(ft.Icons.SEARCH_ROUNDED, "plain", size=40),
                                        stx.Avatar("UR", 4, 40),
                                    ],
                                    spacing=8,
                                )
                            ],
                        ),
                        ft.Container(
                            stx.ToastBody(
                                "Inventario guardado · 1,180 productos",
                                "Deshacer",
                                lambda _: avisar("Cambios deshechos", icon=ft.Icons.UNDO_ROUNDED),
                            ),
                            expand=True,
                            alignment=ft.Alignment.BOTTOM_CENTER,
                            padding=ft.Padding.symmetric(horizontal=20, vertical=18),
                        ),
                    ],
                    spacing=0,
                    expand=True,
                ),
            ],
            spacing=0,
            vertical_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        height=300,
        bgcolor=stx.BG,
        border_radius=24,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        col={"xs": 12, "md": 7},
    )
    lateral = ft.Column(
        [
            caption("NavigationBar (móvil)"),
            stx.NavBar(BARRA, pestana, set_pestana),
            ft.Container(height=4),
            caption("Divider vertical"),
            stx.InfoStrip(["142 sin stock", "371 bajo mínimo", "667 disponibles"]),
        ],
        spacing=10,
        col={"xs": 12, "md": 5},
    )
    return stx.Card(
        ft.ResponsiveRow([vista, lateral], spacing=24),
        heading="Navegación y avisos",
        tag="ft.AppBar · ft.NavigationRail · ft.NavigationBar · ft.SnackBar",
        col=WIDE,
    )


# ─── Tablero ─────────────────────────────────────────────────────────────
@ft.component
def Tablero():
    page = ft.context.page
    dark, set_dark = ft.use_state(page.theme_mode == ft.ThemeMode.DARK)
    departamento, set_departamento = ft.use_state("Plomería")
    extra, set_extra = ft.use_state(True)
    minimo, set_minimo = ft.use_state(40.0)
    receta, set_receta = ft.use_state(0)
    fila, set_fila = ft.use_state(1)
    seccion, set_seccion = ft.use_state("resumen")
    pestana, set_pestana = ft.use_state("inicio")
    borrando, set_borrando = ft.use_state(False)

    def avisar(mensaje: str, icon: ft.IconData = ft.Icons.CHECK_ROUNDED):
        stx.show_toast(page, mensaje, icon=icon)

    def borrar(_):
        set_borrando(False)
        avisar("Receta eliminada", ft.Icons.DELETE_OUTLINE)

    ft.use_dialog(
        stx.Modal(
            "¿Eliminar receta?",
            "«Pollo al limón» y sus 8 ingredientes se borrarán. No se puede deshacer.",
            [
                stx.Button("Cancelar", "secondary", on_click=lambda _: set_borrando(False), height=46),
                stx.Button("Eliminar", "danger", on_click=borrar, height=46),
            ],
            icon=ft.Icons.DELETE_OUTLINE,
            on_dismiss=lambda _: set_borrando(False),
        )
        if borrando
        else None
    )

    return ft.Container(
        ft.Column(
            [
                Encabezado(dark),
                ft.ResponsiveRow(
                    [
                        Tipografia(),
                        IconosAvatar(),
                        Botones(avisar, lambda: set_borrando(True)),
                        Chips(extra, lambda: set_extra(False)),
                        Campos(),
                        Desplegable(departamento, set_departamento),
                        Seleccion(set_dark),
                        Rango(minimo, set_minimo),
                        Progreso(0.72),
                        Tarjetas(minimo),
                        Listas(receta, set_receta),
                        Tabla(fila, set_fila),
                        Dialogo(lambda: set_borrando(True), avisar),
                        Navegacion(seccion, set_seccion, pestana, set_pestana, avisar),
                    ],
                    spacing=24,
                    run_spacing=24,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                ),
            ],
            spacing=28,
        ),
        padding=ft.Padding.symmetric(horizontal=56, vertical=48),
    )


def main(page: ft.Page):
    stx.setup_page(page, "Estándar UI · Flet")
    page.render(Tablero)


if __name__ == "__main__":
    ft.run(main)
