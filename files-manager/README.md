# Gestor de archivos

Aplicación local de Flet 1.0 para explorar una carpeta, buscar elementos por nombre, crear subcarpetas, renombrar y eliminar con confirmación. La interfaz es declarativa (`@ft.component`, `ft.use_state`, `ft.use_memo`, `ft.use_dialog`) y se monta con `page.render(App)`.

Una sola lógica (`shell.py`) y **dos interfaces** declarativas con Flet 1.0.3:

| Carpeta | Interfaz |
| ------- | -------- |
| `NormalVersion/` | Controles nativos de Flet con tema Material (teal). |
| `StandardVersion/` | Controles del **Estándar UI** (`import Standard as stx`, carpeta `standard/` del repo), con modo claro y oscuro. |

## Ejecutar

```bash
pip install -r requirements.txt
cd NormalVersion   && python3 main.py     # o: flet run
cd StandardVersion && python3 main.py
```

Cada `main.py` añade `files-manager/` al `sys.path` para importar `shell`. `StandardVersion` no lleva copia del estándar: añade `../../standard` al `sys.path` y solo funciona dentro de este repositorio.

## Buscador

El campo «Buscar en esta carpeta» filtra por nombre (sin distinguir mayúsculas) **solo entre los elementos de la carpeta actual**:

- Encuentra archivos y carpetas que estén directamente en la carpeta que ves.
- **No** encuentra elementos dentro de subcarpetas, ni en carpetas hermanas o superiores.
- Al entrar a otra carpeta o subir un nivel, la búsqueda se limpia porque su alcance cambia.
- Los elementos ocultos (nombres que empiezan con `.`) no se listan ni se buscan.

La lógica está en `Shell.search()` (`shell.py`) y está cubierta por `tests/test_shell.py`.

## Alcance de seguridad

La carpeta inicial es el límite de navegación de la sesión. La aplicación permite entrar a subcarpetas y volver a sus niveles superiores dentro de ese límite, pero no salir de él. Al llegar a la carpeta inicial, el botón para subir se deshabilita. Las eliminaciones son permanentes y se solicitan con confirmación.

## Estructura

```text
files-manager/
├── shell.py              # navegación, búsqueda y operaciones de archivos acotadas a la carpeta inicial; sin Flet
├── tests/                # pruebas de shell.py
├── NormalVersion/
│   ├── main.py           # componente App (estado y acciones) y punto de entrada
│   ├── ui.py             # Header, LocationBar, SearchBar, EntryRow, diálogos y aviso
│   └── tests/            # render.py + pruebas de componentes
└── StandardVersion/
    ├── main.py           # el mismo App con el estándar
    ├── ui.py             # las mismas piezas con stx (solo SearchBar y los diálogos son @ft.component)
    └── tests/
```

Diferencias de la versión Standard: la «x» de limpiar y el cambio de carpeta reinician el buscador cambiando su `key` (`stx.Input` guarda su propio texto); el botón de subir se atenúa y pierde su handler en la carpeta inicial (`stx.IconButton` no tiene `disabled`); el diálogo de nombre usa un `TextField` nativo dentro de un `AlertDialog` con la forma de `stx.Modal`.

## Pruebas

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -t .             # shell.py, desde files-manager/
(cd NormalVersion   && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -t .)
(cd StandardVersion && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -t .)
```

Los diálogos usan `ft.use_dialog`, que requiere una página real; en las pruebas se parchea y solo se comprueba su contenido.
