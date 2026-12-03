"""Suma de números binarios con el Estándar UI (``import Standard as stx``), Flet 1.0.3.

    python3 main.py        # desde esta carpeta, o: flet run
"""

import sys
from pathlib import Path

import flet as ft

sys.path.append(str(Path(__file__).resolve().parents[2] / "standard"))  # paquete Standard del repo (al final: standard/main.py no debe tapar el nuestro)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # binario.py, compartido por ambas interfaces

import Standard as stx
from binario import MAX_BITS, Suma, es_binario, sumar

APP_TITLE = "Binary Addition"
MAX_CELL = 38  # lado máximo de una casilla de bit
MIN_CELL = 16
GAP = 4  # separación entre casillas
SHEET_WIDTH = 480  # ancho disponible para la suma dentro de la tarjeta
OPERATOR_COLUMN = 28  # ancho de la columna del signo «+»
CARD_WIDTH = 560


def strip_zeros(bits: str) -> str:
    """Quita ceros a la izquierda sin vaciar el valor (``"0010"`` → ``"10"``)."""
    return bits.lstrip("0") or "0"


def cell_size(columns: int) -> int:
    """Lado de casilla para que ``columns`` columnas quepan en la tarjeta."""
    return max(MIN_CELL, min(MAX_CELL, (SHEET_WIDTH - OPERATOR_COLUMN) // columns - GAP))


def validar_binario(valor: str) -> str | None:
    """Mensaje de error del campo, o ``None`` si está vacío o es un binario válido."""
    if valor and not es_binario(valor):
        return "Escribe solo ceros y unos."
    if len(valor) > MAX_BITS:
        return f"Máximo {MAX_BITS} bits por número."
    return None


def Bit(value: str, *, size: int, filled: bool = False) -> ft.Control:
    """Un bit: lleno (acento) si es ``1`` y atenuado si es ``0``."""
    on = filled and value == "1"
    return ft.Container(
        width=size,
        height=size,
        border_radius=size * 0.3,
        alignment=ft.Alignment.CENTER,
        bgcolor=stx.ACCENT if on else stx.SURFACE_2,
        shadow=stx.glow() if on else [],
        content=stx.Mono(value, size * 0.5, stx.ON_ACCENT if on else stx.MUTED),
    )


def BitRow(bits: str, *, size: int, skip: int = 0, filled: bool = False, operator: str = "") -> ft.Control:
    """Fila de casillas alineada a la derecha; ``skip`` casillas vacías al inicio."""
    return ft.Row(
        spacing=GAP,
        alignment=ft.MainAxisAlignment.END,
        controls=[
            ft.Container(width=OPERATOR_COLUMN, content=stx.Display(operator, 22, stx.ACCENT)),
            *[ft.Container(width=size, height=size) for _ in range(skip)],
            *[Bit(bit, size=size, filled=filled) for bit in bits],
        ],
    )


def CarryRow(carries: str, *, size: int) -> ft.Control:
    """Acarreo que entra a cada columna: solo se dibujan los que valen 1."""
    small = size * 3 // 5
    return ft.Row(
        spacing=GAP,
        alignment=ft.MainAxisAlignment.END,
        controls=[
            ft.Container(width=OPERATOR_COLUMN),
            *[
                ft.Container(
                    width=size,
                    height=small,
                    alignment=ft.Alignment.CENTER,
                    content=Bit("1", size=small, filled=True) if carry == "1" else None,
                )
                for carry in carries
            ],
        ],
    )


def AdditionSheet(suma: Suma) -> ft.Control:
    """La suma escrita "en papel": acarreos, sumandos, línea y resultado."""
    size = cell_size(suma.ancho)
    result = strip_zeros(suma.resultado)
    return ft.Column(
        spacing=6,
        horizontal_alignment=ft.CrossAxisAlignment.END,
        controls=[
            stx.Text("Acarreos", 11, stx.MUTED),
            CarryRow(suma.acarreos, size=size),
            BitRow(suma.primero, size=size, skip=suma.ancho - len(suma.primero)),
            BitRow(suma.segundo, size=size, skip=suma.ancho - len(suma.segundo), operator="+"),
            ft.Container(height=3, border_radius=stx.PILL, bgcolor=stx.ACCENT, margin=ft.Margin.symmetric(vertical=4)),
            BitRow(result, size=size, skip=suma.ancho - len(result), filled=True),
        ],
    )


def Equivalence(suma: Suma) -> ft.Control:
    """``5 + 3 = 8``: la misma operación en decimal."""
    a, b, total = suma.decimal
    return ft.Container(
        padding=ft.Padding.symmetric(horizontal=16, vertical=10),
        border_radius=stx.R_BUTTON,
        bgcolor=stx.ACCENT_SOFT,
        content=ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=8,
            controls=[
                ft.Icon(ft.Icons.TAG, size=18, color=stx.ACCENT_INK),
                stx.Mono(f"{a} + {b} = {total}", 16, stx.ACCENT_INK),
                stx.Text("en decimal", 12, stx.MUTED),
            ],
        ),
    )


def Placeholder(message: str) -> ft.Control:
    return ft.Container(
        height=160,
        alignment=ft.Alignment.CENTER,
        content=ft.Column(
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=8,
            controls=[
                ft.Icon(ft.Icons.CALCULATE_OUTLINED, size=40, color=stx.MUTED),
                stx.Text(message, 15, stx.MUTED, text_align=ft.TextAlign.CENTER),
            ],
        ),
    )


@ft.component
def App() -> ft.Control:
    first, set_first = ft.use_state("")
    second, set_second = ft.use_state("")
    reset, set_reset = ft.use_state(0)  # los campos guardan su texto: otra ``key`` los vacía

    ready = es_binario(first) and es_binario(second) and max(len(first), len(second)) <= MAX_BITS
    suma = ft.use_memo(lambda: sumar(first, second) if ready else None, [first, second])

    def clear() -> None:
        set_first("")
        set_second("")
        set_reset(reset + 1)

    result: ft.Control = (
        ft.Column(
            spacing=16,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[AdditionSheet(suma), Equivalence(suma)],
        )
        if suma
        else Placeholder("Escribe dos números binarios y el resultado aparece aquí.")
    )

    header = ft.Row(
        spacing=14,
        controls=[
            stx.IconBadge(ft.Icons.ADD_ROUNDED),
            ft.Column(
                spacing=0,
                tight=True,
                expand=True,
                controls=[
                    stx.Display(APP_TITLE, 24),
                    stx.Text("Suma dos números en base 2", 13, stx.MUTED),
                ],
            ),
            stx.DarkModeSwitch("Oscuro"),
        ],
    )

    return ft.Container(
        padding=32,
        alignment=ft.Alignment.TOP_CENTER,
        content=ft.Container(
            width=CARD_WIDTH,
            content=stx.Card(
                [
                    header,
                    stx.Input(
                        "Primer número",
                        first,
                        hint="101",
                        prefix="0b",
                        monospace=True,
                        validate=validar_binario,
                        on_change=set_first,
                        key=f"primero-{reset}",
                    ),
                    stx.Input(
                        "Segundo número",
                        second,
                        hint="11",
                        prefix="0b",
                        monospace=True,
                        validate=validar_binario,
                        on_change=set_second,
                        key=f"segundo-{reset}",
                    ),
                    result,
                    stx.Button(
                        "Limpiar",
                        "secondary",
                        icon=ft.Icons.CLEANING_SERVICES_OUTLINED,
                        disabled=not (first or second),
                        on_click=lambda _: clear(),
                    ),
                ],
                padding=36,
                spacing=20,
            ),
        ),
    )


def main(page: ft.Page) -> None:
    stx.setup_page(page, APP_TITLE)
    page.window.width = 720
    page.window.height = 860
    page.render(App)


if __name__ == "__main__":
    ft.run(main)
