"""Panel «Dopaje y Materiales»: analiza la unión de dos elementos."""

from __future__ import annotations
from collections.abc import Mapping
import flet as ft
import tokens as tk
from materials import analyze_combination
from models import Analysis, Element
from motion import anim, ms, use_shake

@ft.component
def Analyzer(elements: Mapping[str, Element]) -> ft.Control:
    symbol_a, set_a = ft.use_state("")
    symbol_b, set_b = ft.use_state("")
    result, set_result = ft.use_state(None)  # Analysis | None
    errors, set_errors = ft.use_state(0)
    shake = use_shake(errors)

    def analyze() -> None:
        outcome: Analysis = analyze_combination(elements, symbol_a, symbol_b)
        set_result(outcome)
        if not outcome.ok:
            set_errors(lambda n: n + 1)

    message = result.message if result else ""
    return ft.Container(
        width=tk.CARD_WIDTH,
        height=tk.CARD_HEIGHT,
        border_radius=tk.CARD_RADIUS,
        bgcolor=ft.Colors.GREY_900,
        content=ft.Column(
            controls = [
                ft.Text("Dopaje y Materiales", size=20, weight=ft.FontWeight.BOLD),
                ft.Row(
                    controls = [
                        ft.TextField(
                            label="Elemento A", 
                            width=120, 
                            text_align=ft.TextAlign.CENTER,
                            value=symbol_a, 
                            on_change=lambda e: set_a(e.control.value)
                        ),
                        ft.TextField(
                            label="Elemento B", 
                            width=120, 
                            text_align=ft.TextAlign.CENTER,
                            value=symbol_b, 
                            on_change=lambda e: set_b(e.control.value)
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                ft.Button(content="Analizar Unión", icon=ft.Icons.BOLT, on_click=analyze),
                ft.Container(
                    offset=ft.Offset(shake, 0),
                    animate_offset=anim(tk.SHAKE_STEP, tk.CURVE_SHAKE),
                    content=ft.AnimatedSwitcher(
                        ft.Text(
                            message,
                            key=message or "empty",
                            size=16,
                            weight=ft.FontWeight.BOLD,
                            color=ft.Colors.AMBER_300,
                        ),
                        transition=ft.AnimatedSwitcherTransition.FADE,
                        duration=ms(tk.DUR_BASE),
                        switch_in_curve=tk.CURVE_OUT,
                    ),
                ),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
        ),
    )
