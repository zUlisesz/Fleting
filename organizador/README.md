# Enfoque · Organizador personal

Fecha de creación: 19 de septiembre de 2026.

Lista de tareas con título, prioridad y estado; alta y edición; búsqueda por texto; filtros por estado; resumen global con barra de progreso; modo claro/oscuro; borrado con confirmación y persistencia en SQLite. Una sola lógica (`modelo.py`) y **dos interfaces** con Flet 1.0.3:

| Carpeta | Interfaz | Estilo |
| ------- | -------- | ------ |
| `NormalVersion/` | Controles nativos de Flet con tema Material. | **Imperativo**: los controles se crean una vez y los manejadores los modifican y llaman a `page.update()` (ver el [README principal](../README.md#declarativo-frente-a-imperativo)). |
| `StandardVersion/` | Controles del **Estándar UI** (`import Standard as stx`, carpeta `standard/` del repo), con modo claro y oscuro. | **Declarativo**: `@ft.component`, `ft.use_state`, `ft.use_memo`, `ft.use_dialog`. |

Cada versión usa un estilo distinto a propósito: el Estándar UI es declarativo, así que su versión reescribe la capa de UI completa. La lógica, las reglas y la base de datos son las mismas.

## Requisitos

- Python 3.10 o superior.
- `flet==1.0.3` (ver `requirements.txt`).

## Ejecución

Desde la carpeta de cada versión (ya no es un paquete: importan `modelo` añadiendo `organizador/` al `sys.path`):

```bash
python3 -m pip install -r requirements.txt
cd NormalVersion   && python3 main.py     # o: flet run
cd StandardVersion && python3 main.py
```

`StandardVersion` no lleva copia del estándar: añade `../../standard` al `sys.path` y usa el paquete `Standard` del repo (solo funciona dentro de este repositorio). Ambas versiones comparten la misma base SQLite.

## Recorrido de demostración

1. Intenta agregar un título vacío: aparece un error junto al campo.
2. Agrega «Preparar exposición» con prioridad Alta y «Leer capítulo» con Media.
3. Marca la primera como completada: total 2, pendientes 1, completadas 1.
4. Busca «capítulo»; el resumen sigue siendo global y la lista muestra una tarea.
5. Limpia la búsqueda y usa Editar; el formulario superior cambia a «Guardar cambios».
6. Cancela una eliminación y verifica que el registro sigue presente.
7. Cierra y vuelve a abrir: las tareas conservan sus estados.

## Pruebas

Con `PYTHONDONTWRITEBYTECODE=1`, desde `organizador/`:

```bash
python3 -m unittest discover -s tests -t . -v                     # lógica
(cd NormalVersion   && python3 -m unittest discover -s tests -t .)
(cd StandardVersion && python3 -m unittest discover -s tests -t .)
```

- `tests/test_modelo.py`: validación, persistencia en una base temporal, orden, búsqueda, filtros, ids inexistentes y restricciones de la base.
- `NormalVersion/tests/test_main.py`: construye la interfaz con una página simulada y comprueba el formulario, el error de título vacío y el cambio de tema. No abre ninguna ventana.
- `StandardVersion/tests/test_main.py`: expande los componentes en memoria (`render.py`) sobre una base temporal y comprueba el estado vacío, las tareas guardadas con sus totales, el fallo de almacenamiento, las acciones de cada fila y que un título vacío no escribe nada. Los cambios de estado después de un clic no se re-renderizan en este entorno: se comprueba abriendo la app.

## Arquitectura

```
organizador/
├── modelo.py             # Tarea, validar, Repositorio (SQLite), ESTADOS, ruta_por_defecto; sin Flet
├── requirements.txt
├── tests/                # pruebas de la lógica
├── NormalVersion/
│   ├── main.py           # UI imperativa: controles, manejadores, formulario, confirmación
│   └── tests/            # render.py (compartido en copia) + prueba con página simulada
└── StandardVersion/
    ├── main.py           # UI declarativa con el estándar: App, TareaFila
    └── tests/
```

`modelo.py` es el único con reglas y SQL: consultas parametrizadas y una conexión por operación. Cada `main.py` y cada `tests/__init__.py` añade `organizador/` al `sys.path`.

Flujo imperativo: evento → validación → escritura en el repositorio → recarga → actualización de controles. Flujo declarativo: evento → validación → escritura → `version + 1` → `use_memo` vuelve a listar → nuevo render. En ambos las tareas se identifican por id, no por posición, y el formulario recuerda el id durante una edición.

### Diferencias de la versión Standard

- `stx.Input` y `stx.Select` guardan su propio valor: para llenar o vaciar el formulario (editar, cancelar, guardar) se cambia su `key`. `stx.Input` no limita la longitud al teclear: marca el error a partir de 80 caracteres, y el de título vacío aparece al intentar guardar.
- Métricas con `stx.StatCard`, progreso con `stx.ProgressBar`, prioridad con `stx.Badge` (Alta error, Media aviso, Baja correcto) y borrado con `stx.Modal` abierto con `ft.use_dialog`.
- El título de cada tarea se edita desde el formulario superior, igual que en la versión nativa; `Enter` no envía el formulario (`stx.Input` no tiene `on_submit`).
- Modo oscuro con `stx.DarkModeSwitch`; el cambio de tema ya no se gestiona a mano.

La base se crea vacía en `~/.flet_curso/organizador.sqlite3`; la variable de entorno `FLET_CURSO_DATA_DIR` permite cambiar el directorio.

## Alcance

Pensada para una persona y un volumen pequeño de tareas. No incluye autenticación, sincronización entre sesiones ni migraciones de esquema. El modo oscuro es una preferencia de sesión (`NormalVersion` y `StandardVersion`). Si el almacenamiento no se puede abrir, la app muestra el motivo en pantalla.

## Extensión sugerida

Agregar una fecha límite sin mezclar SQL dentro de los manejadores: primero la validación, el filtro y sus pruebas en `modelo.py`, y después ambas interfaces.

Referencia: [controles oficiales de Flet](https://flet.dev/docs/controls/).
