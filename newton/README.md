# Newton Optimizer & Surface Visualizer

Aplicación de **Flet 1.0** que aplica el método de Newton a una función simbólica de dos variables, muestra cada iteración y dibuja la superficie 3D con la trayectoria calculada.

## Requisitos

- Python 3.10 o superior.
- `flet==1.0.3`, `matplotlib`, `numpy` y `sympy` (ver `requirements.txt`).

## Ejecución

Una sola lógica y **dos interfaces** declarativas con Flet 1.0.3:

| Carpeta | Interfaz |
| ------- | -------- |
| `NormalVersion/` | Controles nativos de Flet con tema Material. |
| `StandardVersion/` | Controles del **Estándar UI** (`import Standard as stx`, carpeta `standard/` del repo), con modo claro y oscuro. |

```bash
python3 -m pip install -r requirements.txt
cd NormalVersion   && python3 main.py     # o: flet run
cd StandardVersion && python3 main.py
```

Cada `main.py` añade `newton/` al `sys.path` para importar `analysis`, así que ya no se ejecuta como paquete con `-m`. `StandardVersion` no lleva copia del estándar: añade `../../standard` al `sys.path` y solo funciona dentro de este repositorio.

## Uso

1. Escribe una expresión de SymPy con **exactamente dos variables**, por ejemplo `(x-2)**4 + (x-2*y)**2`.
2. Escribe el punto inicial separado por coma, por ejemplo `0, 0`.
3. Pulsa **Optimizar** (o `Enter` en cualquiera de los campos).

La app muestra el registro de iteraciones, el estado del resultado y la gráfica. El método localiza puntos estacionarios, que no siempre son mínimos: al converger, el resultado se clasifica con la Hessiana como **mínimo local**, **máximo local** o **punto silla o plano**. Si no se cumple la tolerancia en 14 iteraciones, se muestra la trayectoria recorrida y se avisa que no hubo convergencia.

Los errores de entrada (función inválida, una sola variable, punto mal formado, Hessiana no invertible) se explican en el estado y no detienen la app.

> La función se interpreta con `sympy.sympify`, que evalúa el texto como una expresión de Python. Está pensada para uso local; no la expongas a entradas de terceros.

## Estructura

```text
newton/
├── optimizer.py          # Lógica pura: parseo, iteraciones de Newton y clasificación Hessiana
├── plotting.py           # Superficie y trayectoria como PNG en memoria (matplotlib)
├── analysis.py           # Caso de uso: optimizar + dibujar → Analysis (textos con tono e imagen)
├── tests/                # Pruebas de lógica, análisis y gráfica
├── NormalVersion/
│   ├── main.py           # Header, ProblemForm, LogPanel, ChartPanel y App con controles nativos
│   └── tests/            # render.py + pruebas de componentes
└── StandardVersion/
    ├── main.py           # las mismas piezas con el estándar (Card, Input, Button, DarkModeSwitch…)
    └── tests/
```

`optimizer`, `plotting` y `analysis` no importan Flet, así que se prueban sin abrir una ventana.

### Interfaz declarativa

- Componentes: `Header`, `ProblemForm`, `LogPanel`, `ChartPanel` y `App`. En `NormalVersion` todos son `@ft.component`; en `StandardVersion` solo `ProblemForm` y `App` (el resto son funciones del estándar).
- `App` guarda el estado con `ft.use_state` (función, punto inicial, resultado y si está calculando) y lo deriva en la vista; no hay controles guardados ni mutados.
- Al pulsar **Optimizar**, el cálculo y el dibujo se ejecutan con `asyncio.to_thread`, así que la ventana no se congela y el botón se deshabilita mientras tanto.
- Diferencia: `stx.Input` no tiene `on_submit`, así que en `StandardVersion` `Enter` no lanza la optimización; hay que pulsar el botón.
- `main(page)` configura la ventana (en Standard, con `stx.setup_page`) y llama a `page.render(App)`.

## Pruebas

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -t .             # lógica, desde newton/
(cd NormalVersion   && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -t .)
(cd StandardVersion && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -t .)
```

## Migración a Flet 1.0.3

- UI declarativa (`@ft.component`, `ft.use_state`, `page.render`) en lugar de la clase `NewtonApp` con controles mutables.
- `main.py` es el punto de entrada (antes `app.py`), ahora dentro de `NormalVersion/` y `StandardVersion/`, con imports planos en lugar de relativos.
- Los componentes no admiten `col`: en `ResponsiveRow` se envuelven en `ft.Container(col=...)`.
