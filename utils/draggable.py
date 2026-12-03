"""Arrastrar y soltar con `Draggable` y `DragTarget` (ver README.md)."""

from dataclasses import dataclass, replace

import flet as ft

COLUMNS = (
    ("todo", "Pendiente", ft.Icons.RADIO_BUTTON_UNCHECKED, ft.Colors.AMBER),
    ("doing", "En curso", ft.Icons.AUTORENEW, ft.Colors.BLUE),
    ("done", "Hecho", ft.Icons.CHECK_CIRCLE_OUTLINE, ft.Colors.GREEN),
)


@dataclass(frozen=True)
class Task:
    id: str
    title: str
    column: str


INITIAL = (
    Task("t1", "Diseñar la portada", "todo"),
    Task("t2", "Escribir el README", "todo"),
    Task("t3", "Probar en móvil", "doing"),
    Task("t4", "Publicar versión", "done"),
)


def move(tasks: list[Task], task_id: str, column: str) -> list[Task]:
    """Devuelve la lista con la tarea `task_id` en otra columna."""
    return [replace(t, column=column) if t.id == task_id else t for t in tasks]


@ft.component
def TaskCard(task: Task, color: str) -> ft.Control:
    """Tarjeta arrastrable: `Draggable` envuelve el contenido y lleva `data`."""
    card = ft.Container(
        padding=ft.Padding.symmetric(horizontal=14, vertical=12),
        border_radius=12,
        bgcolor=ft.Colors.SURFACE,
        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
        content=ft.Row(
            spacing=10,
            controls=[
                ft.Icon(ft.Icons.DRAG_INDICATOR, size=18, color=ft.Colors.ON_SURFACE_VARIANT),
                ft.Text(task.title, expand=True),
            ],
        ),
    )
    return ft.Draggable(
        group="task",  # solo los DragTarget del mismo grupo la aceptan
        data=task.id,  # lo que recibirá el destino en e.src.data
        content=ft.GestureDetector(mouse_cursor=ft.MouseCursor.GRAB, content=card),
        # Hueco que queda mientras se arrastra: la tarjeta, atenuada.
        content_when_dragging=ft.Container(
            padding=ft.Padding.symmetric(horizontal=14, vertical=12),
            border_radius=12,
            bgcolor=ft.Colors.with_opacity(0.15, color),
            content=ft.Text(task.title, color=ft.Colors.with_opacity(0.4, ft.Colors.ON_SURFACE)),
        ),
        # Lo que viaja bajo el cursor.
        content_feedback=ft.Container(
            width=220,
            padding=14,
            border_radius=12,
            bgcolor=color,
            shadow=ft.BoxShadow(blur_radius=14, color=ft.Colors.BLACK_26, offset=ft.Offset(0, 6)),
            rotate=ft.Rotate(0.05),
            content=ft.Text(task.title, color=ft.Colors.WHITE, weight=ft.FontWeight.W_600),
        ),
        # En una página con scroll vertical, prioriza el arrastre sobre el scroll.
        affinity=ft.Axis.VERTICAL,
        max_simultaneous_drags=1,
    )


@ft.component
def Lane(
    key_: str,
    title: str,
    icon: ft.IconData,
    color: str,
    tasks: list[Task],
    hovering: bool,
    on_hover,
    on_drop,
) -> ft.Control:
    """Columna que acepta tarjetas: es un `DragTarget`."""
    return ft.DragTarget(
        group="task",
        on_will_accept=lambda e: on_hover(key_ if e.accept else None),
        on_leave=lambda e: on_hover(None),
        on_accept=lambda e: on_drop(key_, e.src.data),
        content=ft.Container(
            padding=14,
            border_radius=18,
            bgcolor=ft.Colors.with_opacity(0.14 if hovering else 0.06, color),
            border=ft.Border.all(2, color if hovering else ft.Colors.TRANSPARENT),
            animate=ft.Animation(150, ft.AnimationCurve.EASE_OUT),
            content=ft.Column(
                spacing=10,
                controls=[
                    ft.Row(
                        spacing=8,
                        controls=[
                            ft.Icon(icon, color=color, size=20),
                            ft.Text(title, weight=ft.FontWeight.W_700),
                            ft.Text(f"{len(tasks)}", color=ft.Colors.ON_SURFACE_VARIANT),
                        ],
                    ),
                    *[TaskCard(t, color) for t in tasks],
                    ft.Container(
                        height=48,
                        alignment=ft.Alignment.CENTER,
                        visible=not tasks,
                        content=ft.Text("Suelta aquí", size=12, italic=True, color=ft.Colors.ON_SURFACE_VARIANT),
                    ),
                ],
            ),
        ),
    )


@ft.component
def Trash(hovering: bool, on_hover, on_drop) -> ft.Control:
    """Papelera: otro DragTarget del mismo grupo que elimina la tarea."""
    return ft.DragTarget(
        group="task",
        on_will_accept=lambda e: on_hover("trash" if e.accept else None),
        on_leave=lambda e: on_hover(None),
        on_accept=lambda e: on_drop("trash", e.src.data),
        content=ft.Container(
            height=64,
            border_radius=16,
            alignment=ft.Alignment.CENTER,
            bgcolor=ft.Colors.RED_100 if hovering else ft.Colors.SURFACE_CONTAINER,
            border=ft.Border.all(2, ft.Colors.RED if hovering else ft.Colors.OUTLINE_VARIANT),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=8,
                controls=[
                    ft.Icon(ft.Icons.DELETE_OUTLINE, color=ft.Colors.RED if hovering else None),
                    ft.Text("Arrastra aquí para eliminar"),
                ],
            ),
        ),
    )


@ft.component
def Tokens() -> ft.Control:
    """Dos grupos distintos: cada ficha solo encaja en su propio hueco."""
    placed, set_placed = ft.use_state({"a": False, "b": False})
    hover, set_hover = ft.use_state(None)

    def token(group: str, label: str, color: str) -> ft.Control:
        chip = ft.Container(
            width=64,
            height=64,
            border_radius=32,
            bgcolor=color,
            alignment=ft.Alignment.CENTER,
            content=ft.Text(label, color=ft.Colors.WHITE, weight=ft.FontWeight.W_800, size=20),
        )
        if placed[group]:
            return ft.Container(width=64, height=64)
        return ft.Draggable(
            group=group,
            data=group,
            content=chip,
            content_when_dragging=ft.Container(width=64, height=64, border_radius=32, bgcolor=ft.Colors.BLACK_12),
            on_drag_start=lambda e: set_hover(None),
            on_drag_complete=lambda e: None,  # se dispara al soltar, acepte o no un destino
        )

    def slot(group: str, color: str) -> ft.Control:
        return ft.DragTarget(
            group=group,
            on_will_accept=lambda e: set_hover(group if e.accept else None),
            on_leave=lambda e: set_hover(None),
            on_accept=lambda e: (set_placed(lambda p: {**p, group: True}), set_hover(None)),
            content=ft.Container(
                width=84,
                height=84,
                border_radius=42,
                alignment=ft.Alignment.CENTER,
                border=ft.Border.all(3, color if hover == group or placed[group] else ft.Colors.OUTLINE),
                bgcolor=color if placed[group] else None,
                content=ft.Icon(ft.Icons.CHECK if placed[group] else ft.Icons.ADD, color=ft.Colors.WHITE if placed[group] else color),
            ),
        )

    return ft.Column(
        spacing=14,
        controls=[
            ft.Row(spacing=24, controls=[token("a", "A", ft.Colors.INDIGO), token("b", "B", ft.Colors.PINK)]),
            ft.Row(spacing=24, controls=[slot("a", ft.Colors.INDIGO), slot("b", ft.Colors.PINK)]),
            ft.Text(
                "¡Completo!" if all(placed.values()) else "Cada ficha solo entra en el hueco de su color.",
                color=ft.Colors.PRIMARY if all(placed.values()) else ft.Colors.ON_SURFACE_VARIANT,
            ),
            ft.TextButton("Reiniciar", icon=ft.Icons.REPLAY, on_click=lambda e: set_placed({"a": False, "b": False})),
        ],
    )


@ft.component
def DraggableDemo() -> ft.Control:
    tasks, set_tasks = ft.use_state(list(INITIAL))
    hover, set_hover = ft.use_state(None)  # id de la zona sobre la que se arrastra

    def drop(target: str, task_id: str) -> None:
        set_hover(None)
        if target == "trash":
            set_tasks(lambda prev: [t for t in prev if t.id != task_id])
        else:
            set_tasks(lambda prev: move(prev, task_id, target))

    return ft.Column(
        spacing=16,
        controls=[
            ft.Text("Draggable", theme_style=ft.TextThemeStyle.DISPLAY_SMALL, weight=ft.FontWeight.W_700),
            ft.Text("Arrastra las tarjetas entre columnas o a la papelera.", color=ft.Colors.ON_SURFACE_VARIANT),
            ft.ResponsiveRow(
                spacing=12,
                run_spacing=12,
                controls=[
                    ft.Container(
                        key=cid,
                        col={"xs": 12, "md": 4},
                        content=Lane(
                            cid,
                            title,
                            icon,
                            color,
                            [t for t in tasks if t.column == cid],
                            hovering=hover == cid,
                            on_hover=set_hover,
                            on_drop=drop,
                        ),
                    )
                    for cid, title, icon, color in COLUMNS
                ],
            ),
            Trash(hover == "trash", set_hover, drop),
            ft.TextButton(
                "Restaurar tareas",
                icon=ft.Icons.RESTORE,
                on_click=lambda e: set_tasks(list(INITIAL)),
            ),
            ft.Divider(),
            ft.Text("Grupos", theme_style=ft.TextThemeStyle.TITLE_MEDIUM),
            Tokens(),
        ],
    )


def main(page: ft.Page) -> None:
    page.title = "Utils · Draggable"
    page.padding = 24
    page.scroll = ft.ScrollMode.AUTO
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.INDIGO)
    page.render(DraggableDemo)


if __name__ == "__main__":
    ft.run(main)
