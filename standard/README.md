# Standard · Estándar UI para los controles de Flet

Fecha de creación: 3 de diciembre de 2026.

El sistema de diseño común del repositorio: **un solo estilo para los controles nativos de Flet 1.0.3** que usan los proyectos, en modo claro y oscuro. Sin bordes, esquinas redondas y elevación marcada. Una sola familia, **Inter** (600 para títulos, cifras y botones; 400–500 para texto y campos), y **JetBrains Mono** solo para importes, fechas y códigos.

Nace del mockup `mocks/Estándar UI — Proyectos Flet.html` (ignorado por git), que trae tres tableros: el inventario de controles usados en el repo y el mismo tablero en claro (índigo `#3E3AEC`) y en oscuro (turquesa `#78DDD8`). Sigue la forma de las familias de la biblioteca *venux*: paquete con `tokens.py`, `visual.py`, `functional.py` y `__init__.py`, y una galería que reproduce el tablero.

Estilo **declarativo** (`@ft.component`, `ft.use_state`, `page.render`). Versión `0.1.0b1` (beta).

## Ejecución

```bash
pip install -r requirements.txt
cd standard && python3 main.py          # o: flet run main.py
```

La galería es el tablero del mockup con todos los controles vivos. El interruptor «Modo oscuro» (tarjeta *Selección*) cambia toda la página de tema.

## Pruebas

```bash
cd standard && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -t .
```

Expanden los componentes en memoria con `tests/render.py`, sin abrir ventana. `ft.context` y `ft.use_dialog` se sustituyen por dobles en las pruebas de la galería.

## Usarlo en un proyecto

Copia la carpeta `Standard/` junto al `main.py` del proyecto (o añade `standard/` al `sys.path`) y llama a `setup_page` antes de `page.render`:

```python
import flet as ft
import Standard as stx


@ft.component
def App():
    nombre, set_nombre = ft.use_state("")
    return stx.Card(
        [
            stx.Input("Nombre", nombre, on_change=set_nombre),
            stx.Button("Guardar", icon=ft.Icons.SAVE, on_click=lambda _: stx.show_toast(ft.context.page, "Guardado")),
        ],
        heading="Perfil",
        tag="ft.TextField",
    )


def main(page: ft.Page):
    stx.setup_page(page, "Mi app")        # dark=True para empezar en oscuro
    page.render(App)


ft.run(main)
```

`setup_page` instala `page.theme` y `page.dark_theme`, así que **los controles nativos sin envolver** (`ft.FilledButton`, `ft.Switch`, `ft.Checkbox`, `ft.Slider`, `ft.DataTable`, `ft.NavigationRail`…) ya salen con el estilo del estándar. Los componentes `stx.*` añaden lo que un tema no puede dar: sombras y halos, etiquetas, estados de error y composición.

## Cómo funciona

- **Dos paletas, un tema por modo.** `LIGHT` y `DARK` (`Palette`) se convierten en un `ft.Theme` completo con `build_theme`: `ColorScheme` y el tema de cada control (botones, chips, switch, checkbox, radio, slider, progreso, card, list tile, divider, data table, dialog, snackbar, app bar, navigation rail/bar, menú, dropdown, tooltip).
- **Roles, no hex.** Los componentes pintan con roles del tema (`stx.ACCENT` es `ft.Colors.PRIMARY`, `stx.SURFACE_2` es `SURFACE_CONTAINER_HIGHEST`…). Flutter los resuelve según el modo, así que `stx.set_dark(page, True)` recolorea toda la página sin reconstruir nada en Python.
- **Éxito, aviso y categorías.** Material 3 no tiene esos roles; el estándar los guarda en los roles `*_fixed` del `ColorScheme`, que ningún control nativo usa: `OK`/`OK_SOFT`, `WARN`/`WARN_SOFT` y los cinco colores de `CATEGORY` (avatares, departamentos).
- **Sombras.** Las opacidades distintas por modo van dentro de los roles `shadow` y `scrim`; `shadow(1|2|3)`, `glow(color)` y `ring(color)` devuelven listas de `ft.BoxShadow`.

## Componentes

| Grupo | Componentes |
| --- | --- |
| Tokens y helpers | `setup_page`, `set_dark`, `build_theme`, `LIGHT`/`DARK`, roles (`ACCENT`, `SURFACE`, `OK`, `WARN`, `ERROR`, `CATEGORY`…), `category`, `tint`, `shadow`, `glow`, `ring`, `Text`, `Display`, `Mono`, `Label`, `CodeTag`, `Span`, `Surface` |
| Bloques | `Card`, `StatCard` (`hero`/`neutral`/`ok`/`warn`/`error`/`accent`), `IconBadge`, `Avatar`, `AvatarGroup`, `Badge`, `CategoryDot`, `InfoStrip`, `Swatch` |
| Acciones | `Button` (`primary`, `tonal`, `elevated`, `secondary`, `ghost`, `danger`), `IconButton` (`filled`, `tonal`, `plain`), `Chip` |
| Progreso | `ProgressBar`, `ProgressRing`, `Skeleton` (`ft.Shimmer`) |
| Listas y datos | `ListItem` (`ft.ListTile`), `DataTable` + `TableColumn` |
| Avisos | `ToastBody` + `show_toast` (`ft.SnackBar`), `ModalBody` + `Modal` (`ft.AlertDialog`) |
| Navegación | `AppBar`, `NavRail`, `NavBar` + `NavItem`, `Brand` |
| Con estado | `Input`, `Select`, `Switch`, `Checkbox`, `Radio`, `Slider`, `Segmented`, `ChipGroup`, `DarkModeSwitch` + `Option` |

Los nombres y firmas siguen a las familias de venux cuando la pieza es la misma (`Button(label, variant, on_click)`, `StatCard`, `Input(label, value, hint, validate, on_change)`, `Option(key, label)`, `heading=`), para que cambiar de estilo sea sobre todo cambiar el import. `Card` y `StatCard` son funciones normales para aceptar `col` dentro de un `ResponsiveRow`.

### Diferencias con el mockup

- La fila elegida de `DataTable` es rectangular: `ft.DataTable` no admite filas redondeadas.
- El anillo de foco de `Select` es un borde de 3 px translúcido (el de `Input` sí es sombra, porque se envuelve en un `Container`).
- La casilla y el radio vacíos son los nativos (radio con aro, no círculo relleno) y el pulgar del slider no lleva anillo.
- `Segmented` se compone con `Container`: `ft.SegmentedButton` no dibuja el segmento elegido como una pastilla elevada. El tema sí estiliza el nativo por si se usa directamente.
- El menú abierto del desplegable no se dibuja fijo: es el menú real de `ft.Dropdown`.

## Estructura

```
standard/
├── main.py                       # punto de entrada: abre la galería
├── requirements.txt              # flet==1.0.3
├── Standard/                     # el paquete (import Standard as stx)
│   ├── __init__.py               # API pública y __version__
│   ├── tokens.py                 # paletas, roles, tema, sombras, helpers de texto
│   ├── visual.py                 # componentes sin estado
│   └── functional.py             # componentes con estado
├── StandardGallery/
│   └── standard_components.py    # el tablero del mockup, vivo
└── tests/                        # render.py + pruebas de tokens, componentes y galería
```
