# Recetario Personal 🍳

Aplicación de escritorio para gestionar recetas, ingredientes y pasos de preparación, construida con Python, **Flet 1.0** y MySQL.

## Características

- Crear, consultar, editar y eliminar recetas.
- Agregar ingredientes con cantidad y unidad (el catálogo reutiliza los ingredientes por nombre) y pasos ordenados.
- Buscar recetas por título.
- Errores de validación y de base de datos mostrados en la propia interfaz: dentro del diálogo, en un aviso o en una pantalla con **Reintentar** si MySQL no responde.
- Interfaz, servicios, repositorios y dominio separados; la lógica se prueba sin MySQL ni ventana.
- Una sola lógica y **dos interfaces** declarativas: nativa (`NormalVersion/`) y con el **Estándar UI** (`StandardVersion/`, `import Standard as stx`, carpeta `standard/` del repo), esta con modo claro y oscuro.

## Requisitos

- Python 3.10 o superior.
- MySQL disponible en el host indicado en `.env`.
- `flet==1.0.3`, `mysql-connector-python`, `pydantic` y `python-dotenv` (ver `requirements.txt`).

## Instalación y configuración

Desde la raíz del repositorio:

```bash
cd recetario
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Edita `.env` con los datos de conexión a MySQL (`RECETARIO_DB_HOST`, `_PORT`, `_USER`, `_PASSWORD`, `_NAME`). El archivo `.env` está ignorado por Git; no agregues contraseñas al repositorio.

Crea la base de datos y carga el esquema incluido en [`schema.sql`](schema.sql):

```sql
CREATE DATABASE coocking;
USE coocking;
```

Ejecuta después el contenido de `schema.sql` en esa base de datos.

## Ejecución

Desde la carpeta `recetario`, con el entorno virtual activado:

```bash
cd NormalVersion   && python3 main.py     # o: flet run
cd StandardVersion && python3 main.py
```

Cada `main.py` añade `recetario/` al `sys.path` para importar `database`, `domain`, `repositories` y `services`; el `.env` se sigue leyendo de `recetario/.env`. `StandardVersion` no lleva copia del estándar: añade `../../standard` al `sys.path` y solo funciona dentro de este repositorio.

## Pruebas

Los repositorios y la conexión se simulan, así que no se necesita MySQL. Desde `recetario/`:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -t . -v             # lógica compartida
(cd NormalVersion   && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -t .)
(cd StandardVersion && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -t .)
```

## Estructura

```text
recetario/
├── database/          # Conexión (config.py) y consultas (query.py, StorageError)
├── domain/            # Modelos pydantic: Recipe, RecipeDetail, Ingredient, Instruction…
├── repositories/      # Una clase por tabla; solo SQL y mapeo a modelos
├── services/          # RecipeService: validación y casos de uso
├── tests/             # Pruebas de la lógica (database, domain, service)
├── schema.sql         # Esquema de las tablas
├── requirements.txt
├── .env.example       # Plantilla de configuración local
├── NormalVersion/
│   ├── main.py        # Punto de entrada: configura la ventana y llama a page.render(App, servicio)
│   ├── ui/            # app, sidebar, detail, dialogs, widgets y theme (colores y medidas)
│   └── tests/         # render.py + pruebas de componentes
└── StandardVersion/
    ├── main.py        # Igual, con stx.setup_page
    ├── ui/            # las mismas piezas con el estándar (sin theme.py: los colores son roles del tema)
    └── tests/
```

### Capas

- **`database`**: abre una conexión por consulta y traduce los errores del driver a `StorageError`. Expone `fetch_all`, `fetch_one` y `execute`.
- **`repositories`**: cada método es una consulta y devuelve modelos tipados (`Recipe`, `IngredientLine`…).
- **`services.RecipeService`**: recibe sus repositorios en el constructor (`create_service()` arma los de MySQL), normaliza y valida los textos y lanza `ValueError` con mensajes aptos para el usuario.
- **`ui`** (en cada versión): solo conoce el servicio; no hay SQL ni acceso a la base.

### Interfaz declarativa

- `App(service)` guarda el estado con `ft.use_state` (recetario cargado, selección, búsqueda, diálogo abierto y aviso) y deriva el resto: la receta seleccionada, la lista filtrada y el detalle (`ft.use_memo`, que se recalcula al subir `revision` tras cada cambio).
- Los diálogos y el aviso son componentes que usan `ft.use_dialog`: se muestran mientras están montados y desaparecen al desmontarse. Si el formulario falla (`ValueError`/`StorageError`), el mensaje aparece en el diálogo y este sigue abierto.
- `page.render(App, create_service())` monta la aplicación.
- En `StandardVersion` solo `App`, los diálogos y `Toast` son `@ft.component`; el resto son funciones del estándar. Los formularios usan `ft.TextField` nativo dentro de un `AlertDialog` con la forma de `stx.Modal` (que solo admite texto), y la lista de recetas usa `stx.ListItem`.

## Cambios de la migración a Flet 1.0.3

- UI declarativa con `@ft.component`, `ft.use_state`, `ft.use_memo`, `ft.use_dialog` y `page.render`, en lugar de funciones anidadas que mutan controles.
- El punto de entrada es `main.py` (antes `app.py`).
- Los repositorios y el servicio pasaron de métodos estáticos con nombres en camelCase a clases con métodos en `snake_case` y devuelven modelos en lugar de diccionarios.
- Se eliminó el código sin uso (actualizar/borrar ingredientes del catálogo, actualizar cantidades y pasos, listar el catálogo).
- Un número de paso inválido ahora se avisa en el diálogo; antes se sustituía en silencio por el siguiente número.
