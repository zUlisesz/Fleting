"""Manejadores de eventos en Flet: síncronos, asíncronos, parciales y de página (ver README.md)."""

import asyncio
import random
from functools import partial

import flet as ft

MAX_LOG = 8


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
def HandlersDemo() -> ft.Control:
    page = ft.context.page

    events, set_events = ft.use_state([])  # registro de lo que ocurre
    # Los controles de entrada son *controlados*: su valor vive en el estado.
    # Cada evento escribe en el registro y vuelve a renderizar; sin `value=`
    # el TextField se vaciaba y Switch/Checkbox volvían a False en cada render.
    text, set_text = ft.use_state("")
    switch_on, set_switch_on = ft.use_state(False)
    checked, set_checked = ft.use_state(False)
    toast, set_toast = ft.use_state(None)  # mensaje del SnackBar
    loading, set_loading = ft.use_state(False)
    query, set_query = ft.use_state("")
    result, set_result = ft.use_state("—")
    zone, set_zone = ft.use_state("Sin interacción")
    hovering, set_hovering = ft.use_state(False)
    size, set_size = ft.use_state((page.width or 0, page.height or 0))
    brightness, set_brightness = ft.use_state(page.platform_brightness)
    ticket = ft.use_ref()  # contador para descartar búsquedas antiguas

    # use_callback devuelve la misma función entre renders (si no cambian
    # las dependencias): útil al pasarla a muchos hijos.
    log = ft.use_callback(
        lambda msg: set_events(lambda prev: [msg, *prev][:MAX_LOG]),
        dependencies=[],
    )

    # --- 1. Síncronos --------------------------------------------------
    def on_plain_click(e: ft.Event[ft.FilledButton]) -> None:
        # `e.control` es el control que originó el evento; `data` lo que se pasó.
        log(f"click · control={type(e.control).__name__} · data={e.control.data!r}")

    def on_no_args() -> None:
        # Flet inspecciona la firma: un manejador sin parámetros también vale.
        log("click · manejador sin argumentos")

    def on_with_arg(e: ft.Event, label: str) -> None:
        log(f"click · partial · label={label}")

    # --- 2. Eventos de TextField ----------------------------------------
    def on_text_change(e: ft.Event[ft.TextField]) -> None:
        set_text(e.control.value)
        log(f"on_change · {e.control.value!r}")

    def on_text_submit(e: ft.Event[ft.TextField]) -> None:
        log(f"on_submit · {e.control.value!r}")
        set_text("")  # limpiar el campo cambiando el estado, no el control

    def on_switch(e: ft.Event[ft.Switch]) -> None:
        set_switch_on(e.control.value)
        log(f"switch · {e.control.value}")

    def on_checkbox(e: ft.Event[ft.Checkbox]) -> None:
        set_checked(e.control.value)
        log(f"checkbox · {e.control.value}")

    # --- 3. Asíncrono: await no bloquea la interfaz ---------------------
    async def on_fetch(e: ft.Event[ft.FilledButton]) -> None:
        set_loading(True)
        try:
            await asyncio.sleep(1.5)  # simula una petición de red
            if random.random() < 0.3:
                raise ConnectionError("el servidor no respondió")
            set_toast("Datos cargados ✔")
            log("async · éxito")
        except ConnectionError as err:
            set_toast(f"Error: {err}")
            log(f"async · fallo · {err}")
        finally:
            set_loading(False)

    # --- 4. Debounce: solo cuenta la última pulsación -------------------
    async def on_search(e: ft.Event[ft.TextField]) -> None:
        value = e.control.value
        set_query(value)
        ticket.current = (ticket.current or 0) + 1
        mine = ticket.current
        await asyncio.sleep(0.4)
        if mine != ticket.current:  # llegó otra pulsación: descartar
            return
        set_result(f"Buscando «{value}»…" if value else "—")
        log(f"debounce · {value!r}")

    # --- 5. Gestos ------------------------------------------------------
    def gesture(name: str):
        """Fábrica de manejadores: cada gesto actualiza la zona y el log."""

        def handler(e: ft.Event) -> None:
            pos = getattr(e, "local_position", None)
            where = f" en ({pos.x:.0f}, {pos.y:.0f})" if pos else ""
            set_zone(f"{name}{where}")
            log(f"gesto · {name}")

        return handler

    # --- 6. Manejadores de página (con limpieza al desmontar) ----------
    def attach_page_handlers():
        page.on_resize = lambda e: set_size((page.width or 0, page.height or 0))
        page.on_platform_brightness_change = lambda e: set_brightness(page.platform_brightness)
        page.on_error = lambda e: log(f"on_error · {e.data}")

        def detach():
            page.on_resize = None
            page.on_platform_brightness_change = None
            page.on_error = None

        return detach

    ft.use_effect(attach_page_handlers, dependencies=[])

    # SnackBar declarativo: se muestra mientras `toast` tenga texto.
    ft.use_dialog(
        ft.SnackBar(
            content=ft.Text(toast),
            open=True,
            show_close_icon=True,
            behavior=ft.SnackBarBehavior.FLOATING,
            duration=2500,
            on_dismiss=lambda e: set_toast(None),
        )
        if toast
        else None
    )

    return ft.Column(
        spacing=16,
        controls=[
            ft.Text(
                "Handlers",
                theme_style=ft.TextThemeStyle.DISPLAY_SMALL,
                weight=ft.FontWeight.W_700,
            ),
            Section(
                "Botones síncronos",
                "Cuatro formas de enlazar un on_click.",
                ft.Row(
                    wrap=True,
                    spacing=8,
                    run_spacing=8,
                    controls=[
                        ft.FilledButton("Con evento", data="id-42", on_click=on_plain_click),
                        ft.FilledTonalButton("Sin argumentos", on_click=on_no_args),
                        ft.OutlinedButton("partial", on_click=partial(on_with_arg, label="A")),
                        ft.TextButton(
                            "lambda",
                            on_click=lambda e: log("click · lambda · sin definir función"),
                        ),
                    ],
                ),
            ),
            Section(
                "TextField, Switch y Checkbox",
                "e.control.value trae el valor actual; on_submit se dispara con Enter.",
                ft.TextField(
                    label="Escribe y pulsa Enter",
                    value=text,
                    border_radius=12,
                    on_change=on_text_change,
                    on_submit=on_text_submit,
                    on_focus=lambda e: log("on_focus"),
                    on_blur=lambda e: log("on_blur"),
                ),
                ft.Row(
                    controls=[
                        ft.Switch(
                            label="Switch",
                            value=switch_on,
                            on_change=on_switch,
                        ),
                        ft.Checkbox(
                            label="Checkbox",
                            value=checked,
                            on_change=on_checkbox,
                        ),
                    ],
                ),
            ),
            Section(
                "Manejador asíncrono",
                "async def se pasa directo (sin lambda); la UI sigue viva mientras espera. "
                "Falla al azar el 30 % de las veces.",
                ft.Row(
                    spacing=12,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.FilledButton(
                            "Cargar datos",
                            icon=ft.Icons.CLOUD_DOWNLOAD,
                            disabled=loading,
                            on_click=on_fetch,
                        ),
                        *([ft.ProgressRing(width=20, height=20, stroke_width=3)] if loading else []),
                    ],
                ),
            ),
            Section(
                "Debounce",
                "Solo se procesa la última pulsación tras 400 ms sin escribir.",
                ft.TextField(
                    label="Buscar",
                    value=query,
                    prefix_icon=ft.Icons.SEARCH,
                    border_radius=12,
                    on_change=on_search,
                ),
                ft.Text(result, color=ft.Colors.PRIMARY),
            ),
            Section(
                "GestureDetector",
                "Toca, doble toque, pulsación larga, clic derecho o pasa el ratón.",
                ft.GestureDetector(
                    mouse_cursor=ft.MouseCursor.CLICK,
                    on_tap=gesture("tap"),
                    on_double_tap=gesture("doble tap"),
                    on_long_press_start=gesture("pulsación larga"),
                    on_secondary_tap=gesture("clic secundario"),
                    on_enter=lambda e: set_hovering(True),
                    on_exit=lambda e: set_hovering(False),
                    content=ft.Container(
                        height=110,
                        border_radius=16,
                        alignment=ft.Alignment.CENTER,
                        bgcolor=ft.Colors.PRIMARY_CONTAINER if hovering else ft.Colors.SECONDARY_CONTAINER,
                        animate=ft.Animation(150, ft.AnimationCurve.EASE_OUT),
                        content=ft.Text(zone, weight=ft.FontWeight.W_600),
                    ),
                ),
            ),
            Section(
                "Eventos de página",
                "on_resize, on_platform_brightness_change y on_error; se registran en use_effect y se quitan al salir.",
                ft.Text(f"Ventana: {size[0]:.0f} × {size[1]:.0f}"),
                ft.Text(f"Brillo del sistema: {brightness.value if brightness else '—'}"),
            ),
            Section(
                "Registro de eventos",
                f"Los últimos {MAX_LOG}, el más reciente arriba.",
                ft.Column(
                    spacing=2,
                    controls=[
                        ft.Text(
                            line,
                            key=f"{i}-{line}",
                            size=12,
                            font_family="Menlo",
                            color=ft.Colors.ON_SURFACE if i == 0 else ft.Colors.ON_SURFACE_VARIANT,
                        )
                        for i, line in enumerate(events)
                    ]
                    or [ft.Text("Sin eventos todavía", size=12, italic=True)],
                ),
                ft.TextButton("Limpiar", icon=ft.Icons.DELETE_OUTLINE, on_click=lambda e: set_events([])),
            ),
        ],
    )


def main(page: ft.Page) -> None:
    page.title = "Utils · Handlers"
    page.padding = 24
    page.scroll = ft.ScrollMode.AUTO
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.TEAL)
    page.render(HandlersDemo)


if __name__ == "__main__":
    ft.run(main)
