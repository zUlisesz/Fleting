"""Núcleo de movimiento sin estilo, reducido a lo que usa la app.

Los números del movimiento (duraciones, curvas, escalas) viven en ``tokens.py``. Los
``ft.Animation`` se crean en cada render con ``anim()`` para respetar ``set_speed``.
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable

import flet as ft

Handler = Callable[[], None]

_speed: float = 1.0


def set_speed(factor: float) -> None:
    """Multiplica todas las duraciones. ``0`` = movimiento reducido."""
    global _speed
    _speed = max(0.0, float(factor))


def reduced() -> bool:
    return _speed == 0


def ms(value: int) -> int:
    return int(round(value * _speed))


def anim(duration: int, curve: ft.AnimationCurve = ft.AnimationCurve.EASE_OUT_CUBIC) -> ft.Animation:
    return ft.Animation(ms(duration), curve)


def use_interaction() -> tuple[bool, bool, dict[str, Handler]]:
    """Hover + press para un ``ft.GestureDetector``: ``(hovered, pressed, handlers)``."""
    hovered, set_hovered = ft.use_state(False)
    pressed, set_pressed = ft.use_state(False)

    def leave() -> None:
        set_hovered(False)
        set_pressed(False)

    handlers: dict[str, Handler] = {
        "on_enter": lambda: set_hovered(True),
        "on_exit": leave,
        "on_tap_down": lambda: set_pressed(True),
        "on_tap_up": lambda: set_pressed(False),
        "on_tap_cancel": lambda: set_pressed(False),
    }
    return hovered, pressed, handlers


_SHAKE: tuple[float, ...] = (-0.06, 0.05, -0.04, 0.03, -0.015, 0.0)


def use_shake(trigger: int, amplitude: float = 1.0, step_ms: int = 55) -> float:
    """Desplazamiento X (fracción del ancho) para el «no» de un error; sube ``trigger`` para sacudir."""
    step, set_step = ft.use_state(len(_SHAKE) - 1)

    async def run() -> None:
        if not trigger or reduced():
            return
        for i in range(len(_SHAKE)):
            set_step(i)
            await asyncio.sleep(step_ms / 1000)

    ft.use_effect(run, [trigger])
    return _SHAKE[step] * amplitude
