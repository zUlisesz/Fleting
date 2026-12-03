"""Referencias a controles: `ft.Ref`, `ft.use_ref` y métodos imperativos (ver README.md)."""

import asyncio
import time

import flet as ft


@ft.component
def Section(title: str, note: str, *controls: ft.Control) -> ft.Control:
    return ft.Container(
        padding=20,
        border_radius=16,
        bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
        content=ft.Column(
            spacing=12,
            controls=[
                ft.Text(title, theme_style=ft.TextThemeStyle.TITLE_MEDIUM),
                ft.Text(note, size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                *controls,
            ],
        ),
    )


@ft.component
def ControlReferencesDemo() -> ft.Control:
    # --- Estado: lo que se ve en pantalla -----------------------------
    name, set_name = ft.use_state("")
    email, set_email = ft.use_state("")
    elapsed, set_elapsed = ft.use_state(0.0)
    running, set_running = ft.use_state(False)
    clicks, set_clicks = ft.use_state(0)

    # --- Referencias a controles: ft.use_ref + ref= ---------------------
    # use_ref() conserva el mismo objeto entre renders; al pasarlo en `ref=`
    # Flet guarda en `.current` el control construido.
    name_field = ft.use_ref()
    email_field = ft.use_ref()
    list_view = ft.use_ref()

    # --- Referencias a valores: no provocan render al cambiar -----------
    renders = ft.use_ref(0)
    renders.current += 1  # se incrementa en cada render, sin `set_state`
    previous_clicks = ft.use_ref(0)
    ticker = ft.use_ref()  # tarea asíncrona del cronómetro
    started_at = ft.use_ref(0.0)

    # `clicks` de la vuelta anterior: se lee antes de actualizarlo.
    before = previous_clicks.current
    previous_clicks.current = clicks

    # --- 1. Foco entre campos ------------------------------------------
    # focus() es una corrutina: el manejador debe ser async y usar await.
    async def focus_name(e: ft.Event) -> None:
        await name_field.current.focus()

    async def name_submitted(e: ft.Event[ft.TextField]) -> None:
        await email_field.current.focus()  # Enter pasa al siguiente campo

    async def email_submitted(e: ft.Event[ft.TextField]) -> None:
        if not name.strip():
            await name_field.current.focus()  # falta el nombre: volver
        else:
            set_clicks(clicks + 1)

    # --- 2. Scroll a un elemento ----------------------------------------
    async def go_to(key: str) -> None:
        await list_view.current.scroll_to(scroll_key=key, duration=500, curve=ft.AnimationCurve.EASE_IN_OUT)

    async def go_top(e: ft.Event) -> None:
        await list_view.current.scroll_to(offset=0, duration=300)

    async def go_bottom(e: ft.Event) -> None:
        await list_view.current.scroll_to(offset=-1, duration=300)  # negativo: desde el final

    # --- 3. Tarea guardada en una referencia ------------------------------
    async def tick() -> None:
        while True:
            await asyncio.sleep(0.05)
            set_elapsed(time.monotonic() - started_at.current)

    def start(e: ft.Event) -> None:
        if ticker.current is None:
            started_at.current = time.monotonic() - elapsed
            ticker.current = ft.context.page.run_task(tick)  # Future cancelable
            set_running(True)

    def stop(e: ft.Event | None = None) -> None:
        if ticker.current is not None:
            ticker.current.cancel()
            ticker.current = None
        set_running(False)

    def reset(e: ft.Event) -> None:
        stop()
        set_elapsed(0.0)

    # Si el componente se desmonta, la tarea no debe quedar viva.
    ft.use_effect(lambda: stop, dependencies=[])

    return ft.Column(
        spacing=16,
        controls=[
            ft.Text("Control references", theme_style=ft.TextThemeStyle.DISPLAY_SMALL, weight=ft.FontWeight.W_700),
            Section(
                "Foco con ref=",
                "Enter en «Nombre» salta a «Correo»; Enter en «Correo» valida. "
                "Los campos son controlados (valor en estado); la ref solo se usa para llamar a focus().",
                ft.TextField(
                    ref=name_field,
                    label="Nombre",
                    value=name,
                    autofocus=True,
                    border_radius=12,
                    on_change=lambda e: set_name(e.control.value),
                    on_submit=name_submitted,
                ),
                ft.TextField(
                    ref=email_field,
                    label="Correo",
                    value=email,
                    border_radius=12,
                    on_change=lambda e: set_email(e.control.value),
                    on_submit=email_submitted,
                ),
                ft.Row(
                    spacing=8,
                    controls=[
                        ft.FilledTonalButton("Enfocar nombre", icon=ft.Icons.CENTER_FOCUS_STRONG, on_click=focus_name),
                        ft.Text(f"Enviados: {clicks}", color=ft.Colors.PRIMARY),
                    ],
                ),
            ),
            Section(
                "scroll_to con ScrollKey",
                "Cada fila lleva key=ft.ScrollKey(...); scroll_to(scroll_key=...) la lleva a la vista. "
                "Un Column con scroll sirve; ListView no, porque construye sus elementos bajo demanda.",
                ft.Row(
                    wrap=True,
                    spacing=8,
                    run_spacing=8,
                    controls=[
                        ft.OutlinedButton("Inicio", icon=ft.Icons.VERTICAL_ALIGN_TOP, on_click=go_top),
                        ft.OutlinedButton("Fila 20", on_click=lambda e: go_to("fila-20")),
                        ft.OutlinedButton("Fila 40", on_click=lambda e: go_to("fila-40")),
                        ft.OutlinedButton("Final", icon=ft.Icons.VERTICAL_ALIGN_BOTTOM, on_click=go_bottom),
                    ],
                ),
                ft.Container(
                    height=200,
                    border_radius=12,
                    border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
                    content=ft.Column(
                        ref=list_view,
                        scroll=ft.ScrollMode.AUTO,
                        spacing=0,
                        controls=[
                            ft.ListTile(
                                key=ft.ScrollKey(f"fila-{i}"),
                                dense=True,
                                leading=ft.Text(f"{i}", weight=ft.FontWeight.W_700),
                                title=ft.Text(f"Fila {i}"),
                            )
                            for i in range(1, 51)
                        ],
                    ),
                ),
            ),
            Section(
                "Valores en use_ref",
                "Cambiar ref.current NO vuelve a renderizar: sirve para contadores internos, "
                "valores anteriores y tareas. Lo que se muestra debe seguir en use_state.",
                ft.Row(
                    wrap=True,
                    spacing=16,
                    controls=[
                        ft.Text(f"Renders de este componente: {renders.current}"),
                        ft.Text(f"clicks ahora: {clicks} · antes: {before}"),
                    ],
                ),
                ft.Row(
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text(f"{elapsed:6.2f} s", size=28, font_family="Menlo", weight=ft.FontWeight.W_700),
                        ft.FilledButton("Iniciar", icon=ft.Icons.PLAY_ARROW, disabled=running, on_click=start),
                        ft.FilledTonalButton("Pausar", icon=ft.Icons.PAUSE, disabled=not running, on_click=stop),
                        ft.IconButton(icon=ft.Icons.RESTART_ALT, tooltip="Reiniciar", on_click=reset),
                    ],
                ),
                ft.Text(
                    "La Future del cronómetro se guarda en una ref para poder cancelarla desde otro botón.",
                    size=12,
                    italic=True,
                    color=ft.Colors.ON_SURFACE_VARIANT,
                ),
            ),
            Section(
                "ft.Ref tipada",
                "ft.Ref[ft.TextField]() también vale como ref=; `.current` guarda una referencia débil al control.",
                ft.Text(
                    "ref_typed = ft.Ref[ft.TextField]()\n"
                    "ft.TextField(ref=ref_typed)\n"
                    "await ref_typed.current.focus()",
                    font_family="Menlo",
                    size=12,
                    selectable=True,
                ),
            ),
        ],
    )


def main(page: ft.Page) -> None:
    page.title = "Utils · Control references"
    page.padding = 24
    page.scroll = ft.ScrollMode.AUTO
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.CYAN)
    page.render(ControlReferencesDemo)


if __name__ == "__main__":
    ft.run(main)
