"""Reglas de materiales, búsqueda y detalle de elementos"""

from __future__ import annotations
from collections.abc import Mapping
from algorithm import calculate_chemistry_data
from models import Analysis, Detail, Element

INVALID_SYMBOLS = "Introduce símbolos válidos (Ej: Si, P, B)"


def normalize_symbol(value: str | None) -> str:
    return (value or "").strip().capitalize()


def classify_valences(v1: int, v2: int) -> str:
    """Clasifica una combinación según los electrones de valencia de ambos elementos."""
    pair = {v1, v2}
    if v1 == 4 and v2 == 4: return "Semiconductor Intrínseco (Estructura pura)"
    if pair == {4, 5}: return "Semiconductor Tipo N (Dopaje con exceso de e⁻)"
    if pair == {3, 4}:  return "Semiconductor Tipo P (Creación de huecos)"
    if v1 <= 3 and v2 <= 3:return "Material Conductor (Enlace Metálico)"
    if v1 >= 6 or v2 >= 6:return "Material Aislante / Dieléctrico"
    return "Combinación de Propiedades Mixtas"


def analyze_combination(
    elements: Mapping[str, Element], 
    raw_a: str | None, 
    raw_b: str | None
) -> Analysis:
    first = elements.get(normalize_symbol(raw_a))
    second = elements.get(normalize_symbol(raw_b))
    if first is None or second is None:
        return Analysis(INVALID_SYMBOLS, ok=False)

    chem_a = calculate_chemistry_data(first.number)
    chem_b = calculate_chemistry_data(second.number)
    if chem_a is None or chem_b is None:
        return Analysis(INVALID_SYMBOLS, ok=False)
    return Analysis(classify_valences(chem_a["valence"], chem_b["valence"]), ok=True)


def matching_symbols(elements: Mapping[str, Element], query: str | None) -> frozenset[str] | None:
    """Símbolos que coinciden con la búsqueda (por símbolo o nombre); ``None`` si no hay búsqueda."""
    term = (query or "").strip().lower()
    if not term:
        return None
    return frozenset(
        symbol
        for symbol, element in elements.items()
        if term in symbol.lower() or term in element.name.lower()
    )


def build_detail(element: Element) -> Detail:
    chemistry = calculate_chemistry_data(element.number)
    if chemistry is None:
        chem_text = "No se pudo calcular la configuración electrónica."
    else:
        chem_text = (
            f"Electrones de Valencia: {chemistry['valence']}   |   Huecos : {chemistry['holes']}\n\n"
            f"Configuración Electrónica: {chemistry['configuration']}"
        )
    return Detail(
        title=f"{element.symbol} — {element.name}",
        info=(
            f"Número Atómico: {element.number}   |   Masa: {element.mass} u\n"
            f"Categoría: {element.category}"
        ),
        chemistry=chem_text,
    )
