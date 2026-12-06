"""Organizador personal con el Estándar UI (``import Standard as stx``), Flet 1.0.3 declarativo.

    python3 main.py        # desde esta carpeta, o: flet run
"""

import sqlite3
import sys
from pathlib import Path

import flet as ft

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))  # modelo.py, compartido por ambas interfaces
sys.path.append(str(AQUI.parents[1] / "standard"))  # paquete Standard del repo (al final: standard/main.py no debe tapar el nuestro)

import Standard as stx
from modelo import ESTADOS, PRIORIDADES, Repositorio, Tarea, ruta_por_defecto

APP_TITLE = "Enfoque · Organizador personal"
MENSAJE_TITULO = "Escribe entre 1 y 80 caracteres."
VACIO = "No hay tareas para este filtro. Agrega una o cambia la búsqueda."
KIND_PRIORIDAD = {"Alta": "error", "Media": "warn", "Baja": "ok"}


def abrir_almacen() -> tuple[Repositorio | None, str | None]:
    """El repositorio, o el motivo por el que no se pudo abrir."""
    try:
        return Repositorio(ruta_por_defecto()), None
    except (OSError, sqlite3.Error) as error:
        return None, f"No se pudo abrir el almacenamiento: {error}"


def titulo_invalido(titulo: str) -> bool:
    return not 1 <= len(titulo.strip()) <= 80


def TareaFila(tarea: Tarea, *, on_completar, on_editar, on_eliminar) -> ft.Control:
    """Una tarea: casilla con su título, prioridad y acciones."""
    return stx.Surface(
        ft.Row(
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=12,
            controls=[
                ft.Container(
                    stx.Checkbox(tarea.titulo, tarea.completada, on_change=lambda v: on_completar(tarea, v)),
                    expand=True,
                ),
                stx.Badge(tarea.prioridad, KIND_PRIORIDAD[tarea.prioridad]),
                stx.IconButton(ft.Icons.EDIT, "tonal", on_click=lambda _: on_editar(tarea), tooltip="Editar tarea", size=40),
                stx.IconButton(
                    ft.Icons.DELETE_OUTLINE, "plain", on_click=lambda _: on_eliminar(tarea), tooltip="Eliminar tarea", size=40
                ),
            ],
        ),
        level=1,
        radius=stx.R_TILE,
        padding=ft.Padding.symmetric(horizontal=16, vertical=10),
        key=f"tarea-{tarea.id}-{tarea.completada}",
    )


@ft.component
def App() -> ft.Control:
    almacen, _ = ft.use_state(abrir_almacen)  # (repo, error); se abre una sola vez
    repo, error_almacen = almacen

    version, set_version = ft.use_state(0)  # sube tras cada escritura: recarga las listas
    titulo, set_titulo = ft.use_state("")
    prioridad, set_prioridad = ft.use_state("Media")
    intento, set_intento = ft.use_state(False)  # se intentó guardar: ya se puede mostrar el error
    edicion, set_edicion = ft.use_state(None)  # id de la tarea que se edita
    formulario, set_formulario = ft.use_state(0)  # otra ``key`` reinicia los campos, que guardan su texto
    consulta, set_consulta = ft.use_state("")
    filtro, set_filtro = ft.use_state("Todas")
    mensaje, set_mensaje = ft.use_state("Agrega tu primera tarea para comenzar.")
    por_borrar, set_por_borrar = ft.use_state(None)  # Tarea pendiente de confirmar

    todas = ft.use_memo(lambda: repo.listar() if repo else [], [version])
    visibles = ft.use_memo(lambda: repo.listar(consulta, filtro) if repo else [], [consulta, filtro, version])

    def cerrar_dialogo(_=None) -> None:
        set_por_borrar(None)

    ft.use_dialog(
        stx.Modal(
            "¿Eliminar tarea?",
            por_borrar.titulo,
            [
                stx.Button("Cancelar", "secondary", on_click=cerrar_dialogo),
                stx.Button("Eliminar", "danger", on_click=lambda _: eliminar(por_borrar)),
            ],
            icon=ft.Icons.DELETE_OUTLINE,
            on_dismiss=cerrar_dialogo,
        )
        if por_borrar
        else None
    )

    if repo is None:
        return ft.Container(padding=32, content=stx.Card(stx.Text(error_almacen, 15, stx.ERROR), heading="Enfoque"))

    def ejecutar(operacion, texto: str) -> bool:
        try:
            operacion()
        except (ValueError, sqlite3.Error, OSError) as error:
            set_mensaje(f"No se completó la acción: {error}")
            return False
        set_mensaje(texto)
        set_version(lambda v: v + 1)
        return True

    def limpiar(_=None) -> None:
        set_edicion(None)
        set_titulo("")
        set_prioridad("Media")
        set_intento(False)
        set_formulario(lambda n: n + 1)

    def guardar(_=None) -> None:
        if titulo_invalido(titulo):
            set_intento(True)
            return
        operacion = (
            (lambda: repo.agregar(titulo, prioridad))
            if edicion is None
            else (lambda: repo.editar(edicion, titulo, prioridad))
        )
        if ejecutar(operacion, "Tarea guardada"):
            limpiar()

    def editar(tarea: Tarea) -> None:
        set_edicion(tarea.id)
        set_titulo(tarea.titulo)
        set_prioridad(tarea.prioridad)
        set_intento(False)
        set_formulario(lambda n: n + 1)
        set_mensaje("Edita la tarea en el formulario superior.")

    def completar(tarea: Tarea, valor: bool) -> None:
        ejecutar(lambda: repo.completar(tarea.id, bool(valor)), "Estado actualizado")

    def eliminar(tarea: Tarea) -> None:
        set_por_borrar(None)
        if ejecutar(lambda: repo.eliminar(tarea.id), "Tarea eliminada") and edicion == tarea.id:
            limpiar()

    completadas = sum(t.completada for t in todas)
    cabecera = ft.Row(
        spacing=14,
        controls=[
            stx.IconBadge(ft.Icons.TASK_ALT),
            ft.Column(
                spacing=0,
                tight=True,
                expand=True,
                controls=[
                    stx.Display("Enfoque", 28),
                    stx.Text("Tu plan, una tarea a la vez · demostración del curso", 13, stx.MUTED),
                ],
            ),
            stx.DarkModeSwitch("Oscuro"),
        ],
    )
    metricas = ft.ResponsiveRow(
        spacing=16,
        run_spacing=16,
        controls=[
            stx.StatCard("Total", str(len(todas)), "hero", col={"xs": 12, "sm": 4}),
            stx.StatCard("Pendientes", str(len(todas) - completadas), "warn", col={"xs": 12, "sm": 4}),
            stx.StatCard("Completadas", str(completadas), "ok", col={"xs": 12, "sm": 4}),
        ],
    )
    formulario_tarjeta = stx.Card(
        [
            stx.Input(
                "¿Qué necesitas hacer?",
                titulo,
                hint="Ej. Preparar la práctica de Python",
                validate=lambda v: MENSAJE_TITULO if (intento and titulo_invalido(v)) or len(v.strip()) > 80 else None,
                on_change=set_titulo,
                key=f"titulo-{formulario}",
            ),
            stx.Select(
                "Prioridad",
                PRIORIDADES,
                prioridad,
                on_change=set_prioridad,
                key=f"prioridad-{formulario}",
            ),
            ft.Row(
                spacing=12,
                wrap=True,
                controls=[
                    stx.Button(
                        "Guardar cambios" if edicion is not None else "Agregar tarea",
                        icon=ft.Icons.CHECK if edicion is not None else ft.Icons.ADD,
                        on_click=guardar,
                    ),
                    *([stx.Button("Cancelar edición", "ghost", on_click=limpiar)] if edicion is not None else []),
                ],
            ),
        ],
        heading="Captura / edición",
    )
    filas = (
        [
            TareaFila(t, on_completar=completar, on_editar=editar, on_eliminar=lambda x: set_por_borrar(x))
            for t in visibles
        ]
        if visibles
        else [ft.Container(stx.Text(VACIO, 15, stx.MUTED, text_align=ft.TextAlign.CENTER), padding=24)]
    )
    lista_tarjeta = stx.Card(
        [
            ft.ResponsiveRow(
                spacing=16,
                run_spacing=16,
                controls=[
                    ft.Container(
                        stx.Input("Buscar tareas", consulta, hint="Título de la tarea", on_change=set_consulta),
                        col={"xs": 12, "sm": 8},
                    ),
                    ft.Container(
                        stx.Select("Mostrar", ESTADOS, filtro, on_change=set_filtro),
                        col={"xs": 12, "sm": 4},
                    ),
                ],
            ),
            ft.Column(filas, spacing=10, tight=True, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
        ],
        heading="Tareas",
    )

    return ft.Container(
        padding=32,
        alignment=ft.Alignment.TOP_CENTER,
        content=ft.Container(
            width=960,
            content=ft.Column(
                spacing=24,
                controls=[
                    cabecera,
                    metricas,
                    stx.Card(
                        stx.ProgressBar(
                            completadas / len(todas) if todas else 0,
                            "Progreso de todas tus tareas",
                            f"{completadas} / {len(todas)}",
                        )
                    ),
                    formulario_tarjeta,
                    stx.Text(mensaje, 13, stx.MUTED),
                    lista_tarjeta,
                    stx.Text("Persistencia local · un usuario · datos conservados al cerrar", 12, stx.MUTED),
                ],
            ),
        ),
    )


def main(page: ft.Page) -> None:
    stx.setup_page(page, APP_TITLE)
    page.window.width = 1040
    page.window.height = 900
    page.render(App)


if __name__ == "__main__":
    ft.run(main)
