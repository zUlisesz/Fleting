"""Audio en Flet: `flet_audio.Audio`, estado, volumen, balance y velocidad (ver README.md)."""

import math
import struct
import tempfile
import wave
from pathlib import Path

import flet as ft
import flet_audio as fta

SAMPLE_RATE = 22050

# Nombre -> frecuencia (Hz). Se generan como WAV al iniciar (ver make_assets).
NOTES = {
    "Do": 261.63,
    "Mi": 329.63,
    "Sol": 392.00,
    "La": 440.00,
}

STATE_LABELS = {
    fta.AudioState.STOPPED: "Detenido",
    fta.AudioState.PLAYING: "Reproduciendo",
    fta.AudioState.PAUSED: "En pausa",
    fta.AudioState.COMPLETED: "Completado",
    fta.AudioState.DISPOSED: "Liberado",
}


def make_tone(path: Path, freq: float, seconds: float = 2.0) -> None:
    """Escribe una onda senoidal WAV (mono, 16 bits) en `path`."""
    frames = int(SAMPLE_RATE * seconds)
    fade = int(SAMPLE_RATE * 0.02)  # 20 ms de entrada/salida: evita el "clic"
    data = bytearray()
    for i in range(frames):
        envelope = min(1.0, i / fade, (frames - i) / fade)
        sample = math.sin(2 * math.pi * freq * i / SAMPLE_RATE)
        data += struct.pack("<h", int(sample * envelope * 0.6 * 32767))
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(bytes(data))


def make_assets() -> str:
    """Crea una carpeta temporal de assets con una nota WAV por frecuencia."""
    assets = Path(tempfile.mkdtemp(prefix="flet_audio_"))
    for name, freq in NOTES.items():
        make_tone(assets / f"{name}.wav", freq)
    return str(assets)


def fmt(ms: float) -> str:
    seconds = int(ms // 1000)
    return f"{seconds // 60}:{seconds % 60:02d}"


@ft.component
def Section(title: str, *controls: ft.Control) -> ft.Control:
    """Tarjeta con título para agrupar cada demostración."""
    return ft.Container(
        padding=20,
        border_radius=16,
        bgcolor=ft.Colors.SURFACE_CONTAINER_LOW,
        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
        content=ft.Column(
            spacing=10,
            controls=[
                ft.Text(
                    title.upper(),
                    size=12,
                    weight=ft.FontWeight.W_700,
                    color=ft.Colors.PRIMARY,
                    style=ft.TextStyle(letter_spacing=1.5),
                ),
                *controls,
            ],
        ),
    )


@ft.component
def AudioDemo() -> ft.Control:
    note, set_note = ft.use_state("La")
    volume, set_volume = ft.use_state(0.8)
    balance, set_balance = ft.use_state(0.0)
    rate, set_rate = ft.use_state(1.0)
    loop, set_loop = ft.use_state(False)
    state, set_state = ft.use_state(fta.AudioState.STOPPED)
    position, set_position = ft.use_state(0)
    duration, set_duration = ft.use_state(0)

    # El Audio es un *servicio*: no se dibuja, se registra en `page.services`.
    # use_ref lo conserva entre renders y la fuente se genera una sola vez.
    player = ft.use_ref()
    if player.current is None:
        player.current = fta.Audio(
            src="/La.wav",  # ruta relativa a assets_dir
            release_mode=fta.ReleaseMode.STOP,  # conserva el buffer: replay inmediato
            on_state_change=lambda e: set_state(e.state),
            on_position_change=lambda e: set_position(e.position),
            on_duration_change=lambda e: set_duration(e.duration.in_milliseconds),
        )
    audio: fta.Audio = player.current

    # --- Alta y baja del servicio: setup + cleanup ----------------------
    def mount_service():
        page = ft.context.page
        page.services.append(audio)

        def cleanup():
            page.services.remove(audio)

        return cleanup

    ft.use_effect(mount_service, [])

    # --- Propiedades reactivas: se mandan al player al cambiar ----------
    # Basta con asignar y llamar a update(); no hay que reproducir de nuevo.
    def sync_properties():
        audio.volume = volume
        audio.balance = balance
        audio.playback_rate = rate
        audio.release_mode = fta.ReleaseMode.LOOP if loop else fta.ReleaseMode.STOP
        audio.update()

    ft.use_effect(sync_properties, [volume, balance, rate, loop])

    # --- Métodos: son corrutinas, los manejadores deben ser async -------
    async def choose_note(e: ft.Event[ft.Dropdown]) -> None:
        set_note(e.control.value)
        audio.src = f"/{e.control.value}.wav"
        audio.update()
        set_position(0)

    async def play(e: ft.Event) -> None:
        await audio.play()

    async def pause(e: ft.Event) -> None:
        await audio.pause()

    async def resume(e: ft.Event) -> None:
        await audio.resume()

    async def stop(e: ft.Event) -> None:
        await audio.pause()
        await audio.seek(0)
        set_position(0)

    async def seek_to(e: ft.Event[ft.Slider]) -> None:
        await audio.seek(int(e.control.value))

    playing = state == fta.AudioState.PLAYING
    paused = state == fta.AudioState.PAUSED

    return ft.SafeArea(
        content=ft.Column(
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,
            spacing=16,
            controls=[
                ft.Text(
                    "Audio en Flet",
                    theme_style=ft.TextThemeStyle.DISPLAY_SMALL,
                    weight=ft.FontWeight.W_700,
                ),
                ft.Text(
                    "flet_audio.Audio reproduce una nota WAV generada al iniciar.",
                    color=ft.Colors.ON_SURFACE_VARIANT,
                ),
                # --- 1. Reproductor -------------------------------------
                Section(
                    "Reproductor",
                    ft.Dropdown(
                        label="Nota",
                        value=note,
                        width=200,
                        border_radius=10,
                        on_select=choose_note,
                        options=[
                            ft.DropdownOption(key=n, text=f"{n} · {hz:.0f} Hz")
                            for n, hz in NOTES.items()
                        ],
                    ),
                    ft.Row(
                        spacing=8,
                        controls=[
                            ft.Button("Reproducir", icon=ft.Icons.PLAY_ARROW, on_click=play),
                            ft.Button(
                                "Pausa",
                                icon=ft.Icons.PAUSE,
                                disabled=not playing,
                                on_click=pause,
                            ),
                            ft.Button(
                                "Reanudar",
                                icon=ft.Icons.PLAY_CIRCLE,
                                disabled=not paused,
                                on_click=resume,
                            ),
                            ft.Button("Detener", icon=ft.Icons.STOP, on_click=stop),
                        ],
                    ),
                    ft.Row(
                        spacing=8,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Text(fmt(position), width=40),
                            ft.Slider(
                                expand=True,
                                min=0,
                                max=max(duration, 1),
                                value=min(position, max(duration, 1)),
                                on_change_end=seek_to,
                            ),
                            ft.Text(fmt(duration), width=40),
                        ],
                    ),
                    ft.Chip(
                        label=STATE_LABELS[state],
                        leading=ft.Icon(
                            ft.Icons.GRAPHIC_EQ if playing else ft.Icons.MUSIC_NOTE
                        ),
                    ),
                ),
                # --- 2. Propiedades -------------------------------------
                Section(
                    "Propiedades",
                    ft.Text(f"Volumen: {volume:.0%}"),
                    ft.Slider(
                        min=0,
                        max=1,
                        divisions=20,
                        value=volume,
                        on_change=lambda e: set_volume(e.control.value),
                    ),
                    ft.Text(f"Balance: {balance:+.1f}  (−1 izquierda · +1 derecha)"),
                    ft.Slider(
                        min=-1,
                        max=1,
                        divisions=20,
                        value=balance,
                        on_change=lambda e: set_balance(e.control.value),
                    ),
                    ft.Text(f"Velocidad: {rate:.2f}×"),
                    ft.Slider(
                        min=0.5,
                        max=2,
                        divisions=6,
                        value=rate,
                        on_change=lambda e: set_rate(e.control.value),
                    ),
                    ft.Switch(
                        label="Repetir en bucle (ReleaseMode.LOOP)",
                        value=loop,
                        on_change=lambda e: set_loop(e.control.value),
                    ),
                ),
            ],
        ),
    )


def main(page: ft.Page) -> None:
    page.title = "Utils · Audio"
    page.padding = 24
    page.scroll = ft.ScrollMode.AUTO
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.DEEP_ORANGE)
    page.dark_theme = ft.Theme(color_scheme_seed=ft.Colors.DEEP_ORANGE)
    page.render(AudioDemo)


if __name__ == "__main__":
    # Los WAV se sirven como assets: es la fuente más fiable en escritorio.
    ft.run(main, assets_dir=make_assets())
