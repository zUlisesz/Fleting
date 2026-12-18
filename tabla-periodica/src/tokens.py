"""Tokens visuales de la app: tamaños y carácter del movimiento."""

import flet as ft

# Tamaños
TILE_SIZE = 55
TILE_RADIUS = 8
TILE_SPACING = 8
CARD_WIDTH = 600
CARD_HEIGHT = 240
CARD_PADDING = 20
CARD_RADIUS = 15

# Movimiento duraciones en msS
DUR_PRESS = 110
DUR_FAST = 220
DUR_BASE = 300
DUR_ENTER = 380
SHAKE_STEP = 55

# Movimientos de curvas
CURVE_OUT = ft.AnimationCurve.EASE_OUT_CUBIC
CURVE_SPRING = ft.AnimationCurve.EASE_OUT_BACK
CURVE_SHAKE = ft.AnimationCurve.EASE_IN_OUT

# Movimientos de escala y opacidad
HOVER_SCALE = 1.08
PRESS_SCALE = 0.94
MATCH_SCALE = 1.15
DIM_SCALE = 0.85
DIM_OPACITY = 0.15
