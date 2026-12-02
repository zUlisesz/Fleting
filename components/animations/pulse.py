"""Latido continuo (escala + opacidad) para llamar la atención."""

import asyncio

import flet as ft


@ft.component
def Pulse(
    content: ft.Control,
    *,
    scale: float = 1.08,
    period: int = 800,
    active: bool = True,
) -> ft.Control:
    """Alterna ``content`` entre tamaño normal y ``scale`` cada ``period`` ms.

    >>> Pulse(ft.Icon(ft.Icons.NOTIFICATIONS), active=hay_pendientes)
    """
    big, set_big = ft.use_state(False)

    task = ft.use_memo(lambda: [None], [])  # guarda la tarea entre renders

    def start():
        if not active:
            return

        async def loop():
            while True:
                await asyncio.sleep(period / 1000)
                set_big(lambda current: not current)

        task[0] = asyncio.get_running_loop().create_task(loop())

    def stop():
        if task[0]:
            task[0].cancel()
            task[0] = None

    # `cleanup` corre al desmontar y antes de relanzar el efecto.
    ft.use_effect(start, [active, period], cleanup=stop)

    on = active and big
    ease = ft.Animation(period, ft.AnimationCurve.EASE_IN_OUT)
    return ft.Container(
        content=content,
        scale=scale if on else 1,
        opacity=1 if not on else 0.85,
        animate_scale=ease,
        animate_opacity=ease,
    )
