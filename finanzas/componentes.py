"""Componentes declarativos de la interfaz de finanzas (Estándar UI)."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from datetime import date

import flet as ft

from . import Standard as stx
from .dominio import (
    CATEGORIAS,
    CATEGORIAS_FILTRO,
    TIPOS,
    TIPOS_FILTRO,
    Filtros,
    Movimiento,
    Resumen,
    moneda,
    moneda_firmada,
)

COLUMNAS_TARJETA = {"xs": 12, "sm": 6, "md": 3}
COLUMNAS_CAMPO = {"xs": 12, "md": 6}
COLUMNAS_FILTRO = {"xs": 12, "md": 4}


def campo(control: ft.Control, columnas: dict[str, int]) -> ft.Container:
    """Un componente con estado no admite ``col``: se envuelve en un contenedor."""
    return ft.Container(control, col=columnas)


# Encabezado y perfiles

@ft.component
def Encabezado() -> ft.Control:
    return ft.Row(
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Row(
                spacing=14,
                controls=[
                    stx.IconBadge(ft.Icons.ACCOUNT_BALANCE_WALLET_ROUNDED),
                    stx.Display("Balance", 32),
                ],
            ),
            stx.DarkModeSwitch(),
        ],
    )


@ft.component
def SelectorPerfil(
    perfiles: Sequence[tuple[int, str]],
    perfil_id: int,
    *,
    on_seleccionar: Callable[[int], None],
    on_crear: Callable[[str], bool],
) -> ft.Control:
    """Selector de perfiles y alta de uno nuevo (``on_crear`` devuelve si tuvo éxito)."""
    nombre, set_nombre = ft.use_state("")
    reinicio, set_reinicio = ft.use_state(0)  # vacía el campo: ``Input`` guarda su propio valor

    def crear(_) -> None:
        if on_crear(nombre):
            set_nombre("")
            set_reinicio(lambda r: r + 1)

    return stx.Card(
        ft.ResponsiveRow(
            vertical_alignment=ft.CrossAxisAlignment.END,
            controls=[
                campo(
                    # ``key`` por perfil: al crear uno nuevo el selector toma su valor.
                    stx.Select(
                        "Perfil",
                        [stx.Option(str(i), n) for i, n in perfiles],
                        str(perfil_id),
                        on_change=lambda k: on_seleccionar(int(k)),
                        key=f"perfil-{perfil_id}-{len(perfiles)}",
                    ),
                    {"xs": 12, "md": 4},
                ),
                campo(
                    stx.Input(
                        "Nombre del nuevo perfil",
                        nombre,
                        on_change=set_nombre,
                        key=f"nuevo-perfil-{reinicio}",
                    ),
                    {"xs": 12, "md": 5},
                ),
                ft.Container(
                    stx.Button("Crear perfil", "tonal", on_click=crear, icon=ft.Icons.PERSON_ADD_ALT_1_ROUNDED),
                    col={"xs": 12, "md": 3},
                ),
            ],
        ),
    )


# Formulario y filtros

@ft.component
def FormularioMovimiento(*, on_guardar: Callable[..., bool]) -> ft.Control:
    """Campos de un movimiento nuevo.

    ``on_guardar(fecha, concepto, categoria, tipo, importe)`` devuelve ``True``
    si se guardó; entonces se limpian concepto e importe.
    """
    concepto, set_concepto = ft.use_state("")
    importe, set_importe = ft.use_state("")
    fecha, set_fecha = ft.use_state(lambda: date.today().isoformat())
    categoria, set_categoria = ft.use_state("Comida")
    tipo, set_tipo = ft.use_state("Gasto")
    reinicio, set_reinicio = ft.use_state(0)

    def guardar(_) -> None:
        if on_guardar(fecha, concepto, categoria, tipo, importe):
            set_concepto("")
            set_importe("")
            set_reinicio(lambda r: r + 1)

    return stx.Card(
        [
            ft.ResponsiveRow(
                spacing=16,
                run_spacing=16,
                controls=[
                    campo(
                        stx.Input("Concepto", concepto, on_change=set_concepto, key=f"concepto-{reinicio}"),
                        COLUMNAS_CAMPO,
                    ),
                    campo(
                        stx.Input(
                            "Importe (MXN)",
                            importe,
                            hint="Ej. 120.50",
                            prefix="$",
                            helper="Sin separador de miles; máximo dos decimales",
                            monospace=True,
                            on_change=set_importe,
                            key=f"importe-{reinicio}",
                        ),
                        COLUMNAS_CAMPO,
                    ),
                    campo(
                        stx.Input(
                            "Fecha (AAAA-MM-DD)", fecha, monospace=True, on_change=set_fecha, key="fecha"
                        ),
                        COLUMNAS_CAMPO,
                    ),
                    campo(stx.Select("Categoría", CATEGORIAS, categoria, on_change=set_categoria), COLUMNAS_CAMPO),
                    campo(stx.Select("Tipo", TIPOS, tipo, on_change=set_tipo), COLUMNAS_CAMPO),
                ],
            ),
            stx.Button("Registrar movimiento", on_click=guardar, icon=ft.Icons.ADD_ROUNDED),
        ],
        heading="Nuevo movimiento",
    )


@ft.component
def PanelFiltros(
    aplicados: Filtros, *, on_aplicar: Callable[[Filtros], str | None]
) -> ft.Control:
    """Borrador de filtros. ``on_aplicar`` devuelve un error o ``None`` si se aplicó."""
    categoria, set_categoria = ft.use_state(aplicados.categoria)
    tipo, set_tipo = ft.use_state(aplicados.tipo)
    mes, set_mes = ft.use_state(aplicados.mes)
    error, set_error = ft.use_state(None)

    def cambiar_mes(valor: str) -> None:
        set_mes(valor)
        set_error(None)

    def aplicar(_) -> None:
        set_error(on_aplicar(Filtros(categoria, mes.strip(), tipo)))

    return stx.Card(
        [
            ft.ResponsiveRow(
                spacing=16,
                run_spacing=16,
                controls=[
                    campo(
                        stx.Select("Categoría", CATEGORIAS_FILTRO, categoria, on_change=set_categoria),
                        COLUMNAS_FILTRO,
                    ),
                    campo(stx.Select("Tipo", TIPOS_FILTRO, tipo, on_change=set_tipo), COLUMNAS_FILTRO),
                    campo(
                        stx.Input(
                            "Mes (AAAA-MM), vacío = todos",
                            mes,
                            hint="2026-09",
                            monospace=True,
                            validate=lambda _: error,
                            on_change=cambiar_mes,
                        ),
                        COLUMNAS_FILTRO,
                    ),
                ],
            ),
            stx.Button("Aplicar filtros", "secondary", on_click=aplicar, icon=ft.Icons.FILTER_ALT_ROUNDED),
        ],
        heading="Filtros",
    )


# Resultados

@ft.component
def PanelResumen(resumen: Resumen) -> ft.Control:
    return ft.ResponsiveRow(
        spacing=16,
        run_spacing=16,
        controls=[
            stx.StatCard("Ingresos · MXN", moneda(resumen.ingresos), "ok", col=COLUMNAS_TARJETA),
            stx.StatCard("Gastos · MXN", moneda(resumen.gastos), "error", col=COLUMNAS_TARJETA),
            stx.StatCard(
                "Saldo del filtro · MXN",
                moneda_firmada(resumen.balance),
                "hero",
                col=COLUMNAS_TARJETA,
            ),
            stx.StatCard("Movimientos", str(resumen.cantidad), "neutral", col=COLUMNAS_TARJETA),
        ],
    )


@ft.component
def Distribucion(resumen: Resumen) -> ft.Control:
    """Barras con la proporción de cada «tipo · categoría» sobre el total filtrado."""
    if not resumen.total:
        return stx.Card(stx.Text("Las proporciones aparecerán al registrar movimientos.", color=stx.MUTED))
    ordenadas = sorted(resumen.categorias.items(), key=lambda par: par[1], reverse=True)
    return stx.Card(
        [
            ft.Container(
                stx.ProgressBar(valor / resumen.total, nombre, f"{moneda(valor)} · {valor / resumen.total:.1%}"),
                key=nombre,
            )
            for nombre, valor in ordenadas
        ],
        heading="Distribución por categoría",
        spacing=18,
    )


@ft.component
def TablaMovimientos(
    movimientos: Sequence[Movimiento], *, on_eliminar: Callable[[Movimiento], None]
) -> ft.Control:
    if not movimientos:
        return stx.Card(
            stx.Text("No hay movimientos para estos filtros.", color=stx.MUTED), heading="Movimientos"
        )

    def fila(m: Movimiento) -> dict:
        signo, color = ("+", stx.OK) if m.es_ingreso else ("-", stx.ERROR)
        return {
            "fecha": m.fecha,
            "concepto": m.concepto,
            "categoria": m.categoria,
            "tipo": m.tipo,
            "importe": stx.Mono(f"{signo}{moneda(m.centavos)}", 13, color, no_wrap=True),
            "accion": stx.IconButton(
                ft.Icons.DELETE_OUTLINE_ROUNDED,
                "plain",
                on_click=lambda _, m=m: on_eliminar(m),
                tooltip="Eliminar movimiento",
                size=40,
            ),
        }

    return stx.Card(
        stx.DataTable(
            [
                stx.TableColumn("fecha", "Fecha", mono=True),
                stx.TableColumn("concepto", "Concepto"),
                stx.TableColumn("categoria", "Categoría"),
                stx.TableColumn("tipo", "Tipo"),
                stx.TableColumn("importe", "MXN", numeric=True),
                stx.TableColumn("accion", "Acción"),
            ],
            [fila(m) for m in movimientos],
        ),
        heading="Movimientos",
        padding=8,
    )


@ft.component
def ConfirmarBorrado(
    movimiento: Movimiento, *, on_confirmar: Callable[[], None], on_cancelar: Callable[[], None]
) -> ft.Control:
    """Diálogo modal visible mientras el componente esté montado."""
    ft.use_dialog(
        stx.Modal(
            "¿Eliminar este movimiento?",
            f"{movimiento.concepto} · {moneda(movimiento.centavos)}",
            actions=[
                stx.Button("Cancelar", "secondary", on_click=lambda _: on_cancelar()),
                stx.Button("Eliminar", "danger", on_click=lambda _: on_confirmar()),
            ],
            icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
            on_dismiss=lambda _: on_cancelar(),
        )
    )
    return ft.Container(visible=False)
