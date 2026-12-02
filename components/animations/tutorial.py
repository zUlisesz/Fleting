"""Cómo funcionan las animaciones en Flet 1.0.

Ejecutar la demo:  python3 -m components.animations.tutorial

1. Animación implícita (la forma habitual)
   Cada control con layout (Container, Image, ...) tiene propiedades
   ``animate_*``: ``animate_opacity``, ``animate_scale``, ``animate_offset``,
   ``animate_position``, ``animate_size``, ``animate_rotation``, ``animate_align``,
   ``animate_margin`` y ``animate`` (para el resto: color, borde, ancho...).
   Tú no dibujas fotogramas: activas la propiedad con una ``ft.Animation`` y,
   cuando cambias el valor final (opacity, scale, offset...), Flet interpola
   desde el valor anterior hasta el nuevo.

       ft.Container(opacity=1, animate_opacity=ft.Animation(400, ft.AnimationCurve.EASE_OUT))

   ``ft.Animation(duracion_ms, curva)``: la curva decide la aceleración
   (LINEAR, EASE_IN, EASE_OUT, EASE_IN_OUT, BOUNCE_OUT...). Un entero o ``True``
   también vale (duración en ms, curva lineal).

2. En el estilo declarativo, el estado dispara la animación
   Se guarda un estado con ``ft.use_state`` y se derivan las propiedades de él.
   Al cambiar el estado el componente se vuelve a renderizar con el nuevo valor
   y el control, que sigue siendo el mismo, anima la diferencia.

3. Animar al montarse
   Un control que aparece ya en su valor final no anima nada. Por eso se
   renderiza primero en el estado inicial (opacity=0) y ``ft.use_effect(..., [])``
   cambia el estado justo después del primer render (ver ``FadeSlideIn``).

4. Animaciones en bucle
   Flet no repite solo: un efecto lanza una tarea asyncio que alterna el estado
   cada ``period`` ms. ``use_effect(..., cleanup=...)`` cancela la tarea al
   desmontar el componente (ver ``Pulse``).

5. Eventos
   ``on_hover``, ``on_click``... cambian el estado (ver ``HoverScale``).
   ``on_animation_end`` avisa cuando termina una animación implícita.

Notas:
   * ``offset`` es una fracción del tamaño del propio control (0.5 = media
     anchura); ``left``/``top`` con ``animate_position`` usan píxeles.
   * ``ft.AnimatedSwitcher`` anima el cambio entre dos controles distintos.
"""

import sys
from pathlib import Path

import flet as ft

if not __package__:  # Ejecutado como script: hace importable `components`.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from components.animations import FadeSlideIn, HoverScale, Pulse  # noqa: E402


def caja(texto: str, color: str) -> ft.Control:
    return ft.Container(
        content=ft.Text(texto, color=ft.Colors.WHITE),
        bgcolor=color,
        padding=20,
        border_radius=12,
    )


@ft.component
def Demo() -> ft.Control:
    # Ejemplo mínimo desde cero: un cuadrado que cambia de tamaño al pulsar.
    grande, set_grande = ft.use_state(False)
    return ft.Column(
        spacing=24,
        controls=[
            ft.Text("Entrada (FadeSlideIn)"),
            FadeSlideIn(caja("Aparezco desde abajo", "#2563EB")),
            FadeSlideIn(caja("Y yo desde la izquierda", "#16A34A"), offset=(-0.3, 0)),
            ft.Text("Hover (HoverScale)"),
            HoverScale(caja("Pasa el cursor", "#9333EA"), scale=1.1),
            ft.Text("Bucle (Pulse)"),
            Pulse(ft.Icon(ft.Icons.NOTIFICATIONS, color="#DC2626", size=40)),
            ft.Text("Desde cero: pulsa el cuadrado"),
            ft.Container(
                width=160 if grande else 80,
                height=80,
                bgcolor="#F59E0B",
                border_radius=12,
                animate=ft.Animation(500, ft.AnimationCurve.BOUNCE_OUT),
                on_click=lambda _: set_grande(not grande),
            ),
        ],
    )


def main(page: ft.Page) -> None:
    page.title = "Tutorial de animaciones"
    page.padding = 24
    page.render(Demo)


if __name__ == "__main__":
    ft.run(main)
