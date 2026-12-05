# Cards · Perfiles de Usuario

Visualizador de tarjetas de usuario generado con **Flet 1.0.3** (UI declarativa) y **Faker**: nombres, teléfonos, direcciones y avatares. Una sola lógica y **dos interfaces**:

| Carpeta | Interfaz |
| ------- | -------- |
| `NormalVersion/` | Controles nativos de Flet con tema Material. |
| `StandardVersion/` | Controles del **Estándar UI** (`import Standard as stx`, carpeta `standard/` del repo), con modo claro y oscuro. |

## Requisitos

- Python 3.10+
- `flet==1.0.3` y `faker` (`requirements.txt`)

```bash
pip install -r requirements.txt
```

## Ejecución

```bash
cd NormalVersion   && python3 main.py     # o: flet run main.py
cd StandardVersion && python3 main.py
```

Ambas leen los avatares de `assets/` (carpeta compartida). `StandardVersion` no lleva copia del estándar: añade `../../standard` al `sys.path`, así que solo funciona dentro de este repositorio.

## Pruebas

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -t .             # lógica, desde cards/
(cd NormalVersion   && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -t .)
(cd StandardVersion && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -t .)
```

## Estructura

```
cards/
├── model.py              # generación de datos falsos (User, generate_users, make_user), sin Flet
├── assets/               # avatares man_1..6 y woman_1..6
├── tests/                # pruebas de la lógica
├── NormalVersion/
│   ├── main.py           # UserCard, Toolbar, App
│   └── tests/            # render.py + pruebas de componentes
└── StandardVersion/
    ├── main.py           # las mismas piezas con el estándar
    └── tests/
```

Cada `main.py` y cada `tests/__init__.py` añade la carpeta `cards/` al `sys.path` para importar `model`.

## Estilo declarativo (Flet 1.0)

La UI se describe como función del estado, en lugar de mutar controles y llamar a `page.update()`:

- `@ft.component` convierte una función en componente que se re-renderiza al cambiar su estado o sus argumentos.
- `ft.use_state` guarda la cantidad de perfiles (1–12) y un contador de versión; los setters disparan el nuevo render.
- `ft.use_memo(..., [cantidad, version])` evita regenerar perfiles en renders que no cambian esas dependencias.
- `page.render(App)` monta el componente raíz; `ft.run(main, assets_dir=...)` inicia la app (la ruta de `assets/` es absoluta, porque `main.py` vive en una subcarpeta).
- `ft.ResponsiveRow` reparte las tarjetas (`col={"xs": 12, "sm": 6, "lg": 3}`); `col` va en un `ft.Container` propio porque un componente no lo expone.

## Diferencias entre las dos interfaces

- **Cantidad:** `NormalVersion` usa `ft.Slider` y `ft.IconButton`; `StandardVersion` usa `stx.Slider` (con la cifra a la derecha) dentro de `stx.Card` y `stx.IconButton` tonal. El slider del estándar guarda su valor, y `on_change` recibe el número, no el evento.
- **Tarjeta:** `stx.Surface` con elevación en lugar de un contenedor translúcido; nombre en `stx.Display`, teléfono en `stx.Mono`, dirección en `stx.Text`. Sin colores propios: todo son roles del tema.
- **Modo oscuro:** solo `StandardVersion` (interruptor «Oscuro» en la cabecera).
- En `StandardVersion`, `UserCard` es una función normal (sin estado), no `@ft.component`.

## Asignación de avatares

El generador baraja los doce avatares disponibles y los asigna sin repetición durante cada ciclo. Si se solicitan más de doce perfiles, inicia un ciclo nuevo, por lo que los avatares solo se repiten después de que todos se hayan usado una vez.

`generate_users()` acepta una semilla opcional para producir el mismo conjunto de perfiles durante demostraciones o pruebas, por ejemplo `generate_users(5, seed=7)`.
