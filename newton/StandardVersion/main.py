"""Newton Optimizer & Surface Visualizer con el Estándar UI (``import Standard as stx``), Flet 1.0.3.

    python3 main.py        # desde esta carpeta, o: flet run
"""

import asyncio
import sys
from pathlib import Path

import flet as ft

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))  # analysis.py, compartido por ambas interfaces
sys.path.append(str(AQUI.parents[1] / "standard"))  # paquete Standard del repo (al final: standard/main.py no debe tapar el nuestro)

import Standard as stx
from analysis import Analysis, Line, Tone, analyze

APP_TITLE = "Newton Optimizer & Surface Visualizer"
DEFAULT_FUNCTION = "(x-2)**4 + (x-2*y)**2"
DEFAULT_POINT = "0, 0"
IDLE_STATUS = Line("Escribe una función y presiona Optimizar.")
RUNNING_STATUS = Line("Calculando iteraciones y generando la superficie...")
PANEL_HEIGHT = 500

TONE_COLORS: dict[Tone, str] = {
    "normal": stx.INK_2,
    "good": stx.OK,
    "warning": stx.WARN,
    "error": stx.ERROR,
}


def tone_text(line: Line, **kwargs) -> ft.Text:
    """``Text`` del estándar coloreado según el tono de la línea."""
    return stx.Text(line.text, color=TONE_COLORS[line.tone], **kwargs)


def Header() -> ft.Control:
    return ft.Row(
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Column(
                spacing=2,
                expand=True,
                controls=[
                    stx.Display(APP_TITLE, 28),
                    stx.Text("Explora el método de Newton para funciones de dos variables.", color=stx.MUTED),
                ],
            ),
            stx.DarkModeSwitch(),
        ],
    )


@ft.component
def ProblemForm(
    function_text: str,
    point_text: str,
    *,
    running: bool,
    on_function_change,
    on_point_change,
    on_optimize,
) -> ft.Control:
    """Función, punto inicial y botón para optimizar (``on_optimize`` es una corrutina)."""

    async def submit(_) -> None:
        await on_optimize()

    return ft.ResponsiveRow(
        vertical_alignment=ft.CrossAxisAlignment.START,
        controls=[
            # Los componentes no tienen `col`: se envuelven en un Container.
            ft.Container(
                col={"xs": 12, "md": 6},
                content=stx.Input(
                    "Función f(x, y)",
                    function_text,
                    helper="Usa exactamente dos variables, por ejemplo x e y.",
                    monospace=True,
                    on_change=on_function_change,
                ),
            ),
            ft.Container(
                col={"xs": 12, "md": 3},
                content=stx.Input(
                    "Punto inicial (x, y)",
                    point_text,
                    helper="Escribe dos números separados por una coma.",
                    monospace=True,
                    on_change=on_point_change,
                ),
            ),
            ft.Container(
                col={"xs": 12, "md": 3},
                padding=ft.Padding.only(top=26),  # alinea el botón con los campos (la etiqueta ocupa esa altura)
                content=stx.Button("Optimizar", "primary", on_click=submit, icon=ft.Icons.PLAY_ARROW, disabled=running),
            ),
        ],
    )


def LogPanel(lines: tuple[Line, ...]) -> ft.Control:
    """Registro de iteraciones; la última línea (el resultado) va en negrita."""
    entries = [
        tone_text(line, weight=stx.W.W_600 if i == len(lines) - 1 else None)
        for i, line in enumerate(lines)
    ]
    return stx.Card(
        [ft.Column(controls=entries, scroll=ft.ScrollMode.AUTO, spacing=8, expand=True)],
        heading="Registro de iteraciones",
        tag="log",
    )


def ChartPanel(analysis: Analysis | None, running: bool) -> ft.Control:
    """Gráfica 3D, o el motivo por el que no hay gráfica."""
    if running:
        content: ft.Control = stx.ProgressRing(None, 48, 5, False)
    elif analysis is None:
        content = stx.Text("La gráfica aparecerá aquí.", color=stx.MUTED)
    elif analysis.image is None:
        content = stx.Text("No se pudo generar la gráfica.", color=stx.ERROR)
    else:
        content = ft.Image(src=analysis.image, fit=ft.BoxFit.CONTAIN, height=PANEL_HEIGHT - 48, border_radius=stx.R_BLOCK)
    return stx.Surface(content, height=PANEL_HEIGHT, padding=16, alignment=ft.Alignment.CENTER)


@ft.component
def App() -> ft.Control:
    function_text, set_function_text = ft.use_state(DEFAULT_FUNCTION)
    point_text, set_point_text = ft.use_state(DEFAULT_POINT)
    analysis, set_analysis = ft.use_state(None)  # Analysis | None
    running, set_running = ft.use_state(False)

    async def optimize() -> None:
        if running:
            return
        set_running(True)
        # El cálculo y el dibujo son pesados: fuera del hilo de la interfaz.
        result = await asyncio.to_thread(analyze, function_text, point_text)
        set_analysis(result)
        set_running(False)

    if running:
        status = RUNNING_STATUS
    elif analysis is None:
        status = IDLE_STATUS
    else:
        status = analysis.status

    return ft.Column(
        spacing=20,
        controls=[
            Header(),
            stx.Card(
                [
                    ProblemForm(
                        function_text,
                        point_text,
                        running=running,
                        on_function_change=set_function_text,
                        on_point_change=set_point_text,
                        on_optimize=optimize,
                    ),
                    tone_text(status),
                ],
                heading="Problema",
                tag="sympify",
            ),
            ft.ResponsiveRow(
                controls=[
                    ft.Container(
                        col={"xs": 12, "md": 4},
                        height=PANEL_HEIGHT,
                        content=LogPanel(() if running or analysis is None else analysis.log),
                    ),
                    ft.Container(
                        col={"xs": 12, "md": 8},
                        content=ChartPanel(analysis, running),
                    ),
                ]
            ),
        ],
    )


def main(page: ft.Page) -> None:
    stx.setup_page(page, APP_TITLE)
    page.window.width = 1100
    page.window.height = 900
    page.padding = 24
    page.scroll = ft.ScrollMode.AUTO
    page.render(App)


if __name__ == "__main__":
    ft.run(main)
