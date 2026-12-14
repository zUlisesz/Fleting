# utils

Casos de uso sueltos de utilidades de Flet 1.0.3. A diferencia de
[`components/`](../components/), que reúne componentes reutilizables, aquí cada
archivo es un ejemplo independiente (con su propio `main`) sobre una pieza del
framework. No hay un `main.py` que los reúna.

Todos usan el estilo **declarativo** (`@ft.component`, `ft.use_state`,
`page.render(...)`). Los ejemplos nuevos fijan `page.scroll = ft.ScrollMode.AUTO` (o `scroll` en la
`View`/columna cuando el layout ocupa toda la ventana).

Ejecutar cualquiera desde esta carpeta:

```bash
cd utils
python3 fonts.py              # o: flet run fonts.py
python3 keyboard_shortcuts.py
python3 audio.py
python3 router/router.py        # barra superior
python3 router/rail_router.py   # rail / barra inferior adaptable
python3 router/views_router.py  # vistas apiladas con AppBar
python3 layout.py
python3 handlers.py
python3 themes.py
python3 draggable.py
python3 control_references.py
```

| Archivo | Tema |
| --- | --- |
| [`fonts.py`](fonts.py) | Fuentes: registro, tema global, `TextStyle`, `TextSpan`, respaldo. |
| [`keyboard_shortcuts.py`](keyboard_shortcuts.py) | Atajos de teclado con `page.on_keyboard_event`. |
| [`audio.py`](audio.py) | `flet_audio.Audio`: servicio, reproducir/pausar/buscar, volumen, balance, velocidad y bucle. |
| [`router/`](router/) | `ft.Router` en tres variantes (barra superior, rail adaptable, vistas apiladas) sobre vistas compartidas. |
| [`layout.py`](layout.py) | `Row`, `Column`, `Stack`, `Row(wrap=True)` y `ResponsiveRow`. |
| [`handlers.py`](handlers.py) | Manejadores de eventos: síncronos, `async`, `partial`, debounce, gestos y de página. |
| [`themes.py`](themes.py) | `ft.Theme`: semilla, claro/oscuro/sistema, temas de componentes y subtemas. |
| [`draggable.py`](draggable.py) | `Draggable` y `DragTarget`: tablero kanban, papelera y grupos. |
| [`control_references.py`](control_references.py) | `ft.use_ref` / `ft.Ref`: foco, `scroll_to`, valores sin render y tareas cancelables. |

## fonts.py

Fuentes en Flet: registro, tema global, estilos de texto y alternativas.

Muestra:

- `page.fonts`: registrar fuentes remotas (URL) o locales (`assets/`).
- `ft.Theme(font_family=...)`: fuente por defecto de toda la app.
- `ft.Text(font_family=..., weight=..., italic=...)` y `ft.TextStyle`.
- `ft.TextSpan`: varios estilos dentro de un mismo texto.
- `font_family_fallback`: qué usar si la fuente no carga (sin red).

Las fuentes remotas necesitan red la primera vez; sin ella Flet usa la
fuente de respaldo y la app sigue funcionando.

## audio.py

Reproducción de audio con `flet-audio` (`pip install flet-audio`).

Muestra:

- `fta.Audio` es un servicio: se registra en `page.services` con `ft.use_effect` (setup + cleanup).
- Notas WAV generadas al iniciar y servidas con `ft.run(assets_dir=...)`; `src` es la ruta dentro de `assets/`.
- Métodos `async`: `play`, `pause`, `resume`, `seek`.
- Eventos `on_state_change`, `on_position_change` y `on_duration_change` para la barra de progreso.
- `volume`, `balance`, `playback_rate` y `ReleaseMode.LOOP/STOP` reactivos.

## keyboard_shortcuts.py

Atajos de teclado en Flet: `page.on_keyboard_event` con hooks.

Muestra:

- Registrar y quitar el manejador con `ft.use_effect` (setup + cleanup).
- Leer `e.key`, `e.ctrl`, `e.shift`, `e.alt` y `e.meta`.
- Atajos que cambian estado: contador, tema, panel de ayuda y búsqueda.
- Foco: `ft.use_ref` + `TextField.focus()` para enfocar la búsqueda.

Atajos (Cmd en macOS, Ctrl en el resto):

| Tecla | Acción |
| --- | --- |
| `↑` / `↓` | Sumar / restar 1 al contador |
| `Shift` + `↑` / `↓` | Sumar / restar 10 |
| `R` | Reiniciar |
| `Ctrl`/`Cmd` + `K` | Enfocar la búsqueda |
| `Ctrl`/`Cmd` + `D` | Alternar tema claro/oscuro |
| `?` | Mostrar / ocultar ayuda |
| `Escape` | Cerrar ayuda y limpiar búsqueda |

## router/

Enrutado declarativo con `ft.Router` y `ft.Route`, en tres variantes que
comparten las mismas pantallas. Se ejecutan como script desde cualquier
carpeta (añaden la raíz del repositorio a `sys.path`).

```text
router/
├── router.py        # 1. barra superior + use_route_outlet (árbol único)
├── rail_router.py   # 2. NavigationRail / NavigationBar según el ancho
├── views_router.py  # 3. manage_views=True: una ft.View por nivel de la URL
└── views/           # contenido de las pantallas, sin marco de navegación
    ├── data.py            # Product, PRODUCTS, NAV_ITEMS, loader
    ├── widgets.py         # Gradient, Pill, Stat, SectionTitle
    ├── home.py            # portada con degradado, cifras y destacados
    ├── products.py        # ProductCard + catálogo (ResponsiveRow)
    ├── product_detail.py  # detalle (ruta :pid, loader, estado local)
    └── about.py           # «Acerca de» y 404
```

Las vistas solo devuelven contenido; cada router aporta su marco. Por eso
`views_router.py` las envuelve en `ft.View` + `ft.AppBar` y los otros dos en un
layout. Rutas comunes: `/`, `/products`, `/products/<id>`, `/about` y 404.

| Variante | Qué muestra |
| --- | --- |
| `router.py` | Ruta de layout sin `path`, `use_route_outlet()`, ruta índice, ruta dinámica `:pid` con `loader=` + `use_route_loader_data()` / `use_route_params()`, `ft.is_route_active(...)`, `page.navigate(...)` y `not_found=`. `page.render` + `page.scroll = AUTO`. |
| `rail_router.py` | Mismo árbol, pero el layout elige `NavigationRail` (≥ 700 px) o `NavigationBar` (< 700 px) escuchando `page.on_resize` en un `use_effect`; el índice seleccionado se deriva de `use_route_location()`. El shell ocupa toda la ventana, así que el scroll está en su columna de contenido y no en la página. |
| `views_router.py` | `ft.Router(manage_views=True)` + `page.render_views`: cada nivel de la ruta es una `ft.View` apilada con botón «atrás» automático, y `/about` es una ruta `modal=True` con `fullscreen_dialog=True`. Cada `View` lleva `scroll=AUTO`. |

## layout.py

Maquetación con los contenedores básicos de Flet.

Muestra:

- `Row` / `Column`: `alignment`, `vertical_alignment`, `spacing`, `expand`.
- `Container`: `padding`, `margin`, `alignment`, `border_radius`, `width`.
- `Stack` con `left`/`top`/`right`/`bottom` para superponer.
- `Row(wrap=True)`: salto automático de línea (`spacing`, `run_spacing`); en
  Flet 1.0 reemplaza a `Wrap`.
- `ResponsiveRow` con `col={"sm": ..., "md": ..., "lg": ...}`; redimensiona la
  ventana para ver cómo cambian las columnas.
- `Divider` y `VerticalDivider`.

## handlers.py

Manejadores de eventos (`on_click`, `on_change`, `on_resize`…).

Muestra:

- Firmas válidas: `def h(e)`, `def h()`, `functools.partial` y `lambda`; `e.control`
  y `e.control.data` para saber quién originó el evento.
- `TextField`: `on_change`, `on_submit`, `on_focus`, `on_blur`; `Switch` y
  `Checkbox` con `e.control.value`.
- `async def` pasado directamente (sin `lambda`), con estado de carga y
  `try/except/finally`; el resultado se avisa con un `SnackBar` vía `ft.use_dialog`.
- Debounce con `ft.use_ref` (solo cuenta la última pulsación).
- `GestureDetector`: `on_tap`, `on_double_tap`, `on_long_press_start`,
  `on_secondary_tap`, `on_enter`/`on_exit` y `mouse_cursor`.
- Eventos de página (`on_resize`, `on_platform_brightness_change`, `on_error`)
  registrados en `ft.use_effect` y retirados en el cleanup.
- `ft.use_callback` y el setter de `use_state` con función (`set_x(lambda prev: ...)`)
  para un registro de eventos que no se queda con estado viejo.

## themes.py

Temas con `ft.Theme`.

Muestra:

- `color_scheme_seed`: Material 3 genera todo el `ColorScheme` desde un color.
- `page.theme`, `page.dark_theme` y `page.theme_mode` (`LIGHT` / `DARK` /
  `SYSTEM`) cambiados desde un `use_effect` con `SegmentedButton`.
- Temas de componentes (`FilledButtonTheme`, `CardTheme`, `ChipTheme`,
  `SliderTheme`, `TextTheme`, `visual_density`) para cambiar el aspecto por
  defecto sin tocar las vistas.
- Paleta de roles del `ColorScheme` (`ft.Colors.PRIMARY`, `SURFACE_CONTAINER_HIGH`…).
- Subtema local: `Container(theme=..., theme_mode=...)`.

## draggable.py

Arrastrar y soltar.

Muestra:

- `Draggable`: `group`, `data`, `content`, `content_when_dragging` (el hueco),
  `content_feedback` (lo que viaja bajo el cursor), `affinity`,
  `max_simultaneous_drags`, `on_drag_start` y `on_drag_complete`.
- `DragTarget`: `group`, `on_will_accept` (con `e.accept`), `on_accept`
  (con `e.src.data`), `on_leave` y resaltado mientras se arrastra encima.
- Un tablero kanban: mover tarjetas entre columnas y a una papelera, con el
  estado en `use_state` y funciones puras (`move`) para cambiarlo.
- Grupos: dos fichas de grupos distintos que solo encajan en su propio hueco.

Un `Draggable` solo lo acepta un `DragTarget` del mismo `group`.

## control_references.py

Referencias a controles y a valores.

Muestra:

- `ft.use_ref()` + `ref=` en un control: `.current` apunta al control construido
  (también sirve `ft.Ref[ft.TextField]()`, que guarda una referencia débil).
- Métodos imperativos con `await`: `TextField.focus()` y
  `Column.scroll_to(scroll_key=..., offset=..., duration=..., curve=...)`, con
  `key=ft.ScrollKey(...)` en cada fila. `ListView` no admite `scroll_to` por
  clave porque construye sus elementos bajo demanda.
- Valores en `use_ref`: cambiar `.current` no renderiza; sirve para contadores,
  valores previos y para guardar la tarea de un cronómetro (`page.run_task`) y
  cancelarla desde otro botón o al desmontar.
- Regla práctica: lo que se ve va en `use_state`; la ref es para llamar métodos
  del control y para valores internos.
