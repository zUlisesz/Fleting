"""Configuración electrónica, electrones de valencia y huecos (lógica pura, sin Flet)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import NamedTuple, TypedDict

MAX_ATOMIC_NUMBER = 118

# Excepciones conocidas al orden de llenado: número atómico -> {subnivel: electrones}.
ORBITAL_EXCEPTIONS: dict[int, dict[str, int]] = {
    24: {"4s": 1, "3d": 5},  # Cromo
    29: {"4s": 1, "3d": 10},  # Cobre
    57: {"4f": 0, "5d": 1},  # Lantano
    41: {"5s": 1, "4d": 4},  # Niobio
    42: {"5s": 1, "4d": 5},  # Molibdeno
    44: {"5s": 1, "4d": 7},  # Rutenio
    45: {"5s": 1, "4d": 8},  # Rodio
    46: {"5s": 0, "4d": 10},  # Paladio
    47: {"5s": 1, "4d": 10},  # Plata
    64: {"4f": 7, "5d": 1},  # Gadolinio
    78: {"6s": 1, "5d": 9},  # Platino
    79: {"6s": 1, "5d": 10},  # Oro
}


class Subshell(NamedTuple):
    """Subnivel de energía: número cuántico principal, secundario, capacidad y etiqueta."""

    n: int
    l: int
    capacity: int
    label: str


# Orden de llenado de Madelung.
FILLING_ORDER: tuple[Subshell, ...] = (
    Subshell(1, 0, 2, "1s"), Subshell(2, 0, 2, "2s"), Subshell(2, 1, 6, "2p"),
    Subshell(3, 0, 2, "3s"), Subshell(3, 1, 6, "3p"), Subshell(4, 0, 2, "4s"),
    Subshell(3, 2, 10, "3d"), Subshell(4, 1, 6, "4p"), Subshell(5, 0, 2, "5s"),
    Subshell(4, 2, 10, "4d"), Subshell(5, 1, 6, "5p"), Subshell(6, 0, 2, "6s"),
    Subshell(4, 3, 14, "4f"), Subshell(5, 2, 10, "5d"), Subshell(6, 1, 6, "6p"),
    Subshell(7, 0, 2, "7s"), Subshell(5, 3, 14, "5f"), Subshell(6, 2, 10, "6d"),
    Subshell(7, 1, 6, "7p"),
)
_POSITION: dict[str, int] = {s.label: i for i, s in enumerate(FILLING_ORDER)}


class ChemistryData(TypedDict):
    configuration: str
    valence: int
    holes: int


@dataclass(slots=True)
class _Occupancy:
    subshell: Subshell
    electrons: int


def _fill(atomic_number: int) -> tuple[list[_Occupancy], int] | None:
    """Llena los subniveles en orden; devuelve la ocupación y el mayor ``n`` alcanzado."""
    remaining = atomic_number
    occupancy: list[_Occupancy] = []
    max_n = 0
    for subshell in FILLING_ORDER:
        if remaining <= 0:
            break
        electrons = min(remaining, subshell.capacity)
        occupancy.append(_Occupancy(subshell, electrons))
        max_n = max(max_n, subshell.n)
        remaining -= electrons
    return (occupancy, max_n) if remaining == 0 else None


def _apply_exceptions(occupancy: list[_Occupancy], exceptions: dict[str, int]) -> None:
    """Sustituye los electrones de los subniveles excepcionales y añade los que faltaban."""
    present = {item.subshell.label for item in occupancy}
    for item in occupancy:
        corrected = exceptions.get(item.subshell.label)
        if corrected is not None:
            item.electrons = corrected
    for subshell in FILLING_ORDER:
        if subshell.label in exceptions and subshell.label not in present:
            occupancy.append(_Occupancy(subshell, exceptions[subshell.label]))
    occupancy.sort(key=lambda item: _POSITION[item.subshell.label])


def calculate_chemistry_data(atomic_number: object) -> ChemistryData | None:
    """Datos de un número atómico real (entero entre 1 y 118); ``None`` si no es válido."""
    if type(atomic_number) is not int or not 1 <= atomic_number <= MAX_ATOMIC_NUMBER:
        return None

    filled = _fill(atomic_number)
    if filled is None:
        return None
    occupancy, max_n = filled

    _apply_exceptions(occupancy, ORBITAL_EXCEPTIONS.get(atomic_number, {}))
    if sum(item.electrons for item in occupancy) != atomic_number:
        return None

    valence = sum(item.electrons for item in occupancy if item.subshell.n == max_n)
    target = 2 if max_n == 1 else 8
    return ChemistryData(
        configuration=" ".join(f"{item.subshell.label}^{item.electrons}" for item in occupancy),
        valence=valence,
        holes=max(target - valence, 0),
    )
