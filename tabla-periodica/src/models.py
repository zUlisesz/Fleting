"""Tipos de dominio de la tabla periódica """
from __future__ import annotations

from dataclasses import dataclass, field

# Disposición visual: filas de símbolos; ``None`` marca una celda vacía.
Table = list[list[str | None]]


@dataclass(frozen=True, slots=True)
class Element:
    symbol: str
    name: str
    number: int
    mass: float | int
    category: str


@dataclass(frozen=True, slots=True)
class GradientSpec:
    """Degradado de una categoría: esquinas (``top_left``…) y nombres de ``ft.Colors``."""

    begin: str
    end: str
    colors: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Dataset:
    elements: dict[str, Element]
    table: Table
    gradients: dict[str, GradientSpec] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class Analysis:
    """Resultado de combinar dos elementos; ``ok`` es falso si algún símbolo no existe."""

    message: str
    ok: bool


@dataclass(frozen=True, slots=True)
class Detail:
    """Textos ya formateados de un elemento seleccionado."""

    title: str
    info: str
    chemistry: str
