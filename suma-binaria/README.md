# Suma binaria

Suma dos números binarios y muestra la operación "en papel": los acarreos de cada columna, los sumandos alineados, la línea y el resultado, junto con su equivalente en decimal. Construida con **Flet 1.0.3** y UI declarativa, en **dos interfaces** sobre la misma lógica:

| Carpeta | Interfaz |
| ------- | -------- |
| `NormalVersion/` | Controles nativos de Flet con tema Material (índigo). |
| `StandardVersion/` | Controles del **Estándar UI** (`import Standard as stx`, carpeta `standard/` del repo), con modo claro y oscuro. |

## Uso

Escribe dos números binarios (solo `0` y `1`, hasta 16 bits). El resultado se calcula mientras escribes; **Limpiar** vacía ambos campos.

| Primer número | Segundo número | Resultado | Decimal |
| ------------- | -------------- | --------- | ------- |
| `101`         | `11`           | `1000`    | 5 + 3 = 8 |

## Ejecución

```bash
python3 -m pip install -r requirements.txt
cd NormalVersion   && python3 main.py     # o: flet run
cd StandardVersion && python3 main.py
```

`StandardVersion` no lleva copia del estándar: añade `../../standard` al `sys.path` y usa el paquete `Standard` del repo (por eso solo funciona dentro de este repositorio).

## Pruebas

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -t .            # lógica, desde suma-binaria/
(cd NormalVersion   && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -t .)
(cd StandardVersion && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -t .)
```

## Estructura

```
suma-binaria/
├── binario.py            # lógica pura (es_binario, sumar, Suma), sin Flet; la usan ambas interfaces
├── tests/                # pruebas de la lógica (incluye comparación contra la suma de enteros)
├── NormalVersion/
│   ├── main.py           # App, BinaryField, AdditionSheet, BitRow, CarryRow, Bit, Equivalence, Placeholder
│   └── tests/            # render.py + pruebas de componentes
└── StandardVersion/
    ├── main.py           # App (con estado) y la hoja de suma como funciones con el estándar
    └── tests/
```

`sumar` lanza `ValueError` con un mensaje si la entrada no es válida. Cada `main.py` y cada `tests/__init__.py` añade la carpeta `suma-binaria/` al `sys.path` para importar `binario`.

## Cómo está hecha

- `App` guarda solo los dos textos con `ft.use_state`. El resultado se **deriva** de ellos con `ft.use_memo`; no hay botón "Sumar" ni se asigna `salida.value`.
- El tamaño de las casillas se calcula según el número de columnas para que la suma siempre quepa en la tarjeta.
- Resultado en vivo (antes había un botón **ADD**) y errores de entrada con `ValueError` en lugar del texto `"TYPE VALID BINARY NUMBERS"`.

### Diferencias entre las dos interfaces

- **Entrada:** `NormalVersion` usa `ft.TextField` con `input_filter` y `max_length`, así que no deja escribir otra cosa. `stx.Input` no filtra: marca el error («Escribe solo ceros y unos.», «Máximo 16 bits por número.») y la suma aparece cuando ambos campos son válidos.
- **Limpiar:** `stx.Input` guarda su propio texto, así que `StandardVersion` los vacía cambiando su `key`.
- **Colores:** `StandardVersion` pinta con roles del tema (`stx.ACCENT`, `stx.SURFACE_2`…), no con hex, por eso el interruptor «Oscuro» recolorea todo sin reconstruir.
