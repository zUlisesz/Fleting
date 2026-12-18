# Tabla Periódica e Ingeniería de Materiales

Aplicación interactiva construida con Flet para explorar los 118 elementos de
la tabla periódica y relacionar sus electrones de valencia con casos básicos de
materiales y dopaje.

## Funciones disponibles

- Visualización de la tabla periódica organizada por categorías de elementos.
- Búsqueda por símbolo o nombre; los elementos coincidentes se resaltan.
- Consulta de número atómico, masa, categoría, configuración electrónica,
  electrones de valencia y huecos de un elemento.
- Validación estricta de números atómicos enteros entre 1 y 118 antes de
  calcular una configuración electrónica.
- Configuraciones electrónicas ajustadas para las excepciones conocidas de
  cromo y cobre.
- Análisis de dos símbolos químicos para clasificar combinaciones básicas como
  semiconductor intrínseco, dopaje tipo N, dopaje tipo P, conductor o aislante.

## Requisitos

- Python 3.10 o superior.
- Dependencias declaradas en `requirements.txt` (`flet==1.0.3` y los paquetes
  de ejecución, web y pruebas de Flet, todos en la misma versión).

Este proyecto es de **UI declarativa** (`@ft.component`, `ft.use_state`,
`page.render`; ver el [README principal](../README.md#declarativo-frente-a-imperativo))
y declara más dependencias que el resto, por lo que conviene instalarlas en un
entorno propio.

## Instalación

Desde la carpeta `tabla-periodica`:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Ejecución

Con el entorno virtual activado, ejecuta la aplicación de escritorio:

```bash
flet run src/main.py
```

Para iniciarla como aplicación web:

```bash
flet run --web src/main.py
```

## Uso

1. Escribe un símbolo o nombre en **Buscar elemento...** para ubicarlo en la
   tabla.
2. Haz clic en una celda para mostrar sus propiedades químicas.
3. En **Dopaje y Materiales**, captura dos símbolos válidos, por ejemplo `Si`
   y `P`, y selecciona **Analizar Unión**.

## Verificación

Desde la carpeta del proyecto:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p "test_[alc]*.py"   # lógica y UI sin ventana
python -m pytest                           # todo, incluida la integración (requiere flet[test])
flet test macos .                          # integración (tests/test_main.py)
```

La primera ejecución de las pruebas de integración puede descargar los
componentes de Flutter requeridos por Flet.

## Estructura principal

- `src/main.py`: punto de entrada; configura la página y llama a `page.render(App, dataset)`.
- `src/app.py`: componente raíz `App` (estado de búsqueda y selección).
- `src/components/`: `element_tile.py` (casilla con hover/press), `periodic_grid.py`,
  `detail_card.py` (tarjeta con transición entre elementos) y `analyzer.py`
  (dopaje, con sacudida en los errores).
- `src/motion.py` y `src/tokens.py`: hooks de movimiento y
  tokens de tamaño, duración, curva y escala.
- `src/models.py`, `src/data.py`, `src/materials.py`, `src/algorithm.py`: lógica
  tipada sin Flet (dataclasses, carga de JSON, reglas de materiales, búsqueda y
  configuración electrónica).
- `src/elements.json`, `src/table.json`, `src/colors.json`: datos, disposición y colores.
- `tests/`: `test_algorithm.py`, `test_logic.py`, `test_components.py`
  (con `render.py`) y `test_main.py` (integración).

## Empaquetado

Flet permite crear distribuciones para plataformas específicas desde esta
carpeta. Por ejemplo:

```bash
flet build web
flet build macos
flet build apk
```

Consulta la documentación oficial de Flet para los requisitos de firma y
publicación de cada plataforma.
