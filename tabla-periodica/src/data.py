"""Carga de los JSON de datos a estructuras tipadas."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from models import Dataset, Element, GradientSpec, Table

BASE_DIR = Path(__file__).resolve().parent


def load_json(filename: str, base_dir: Path = BASE_DIR) -> Any:
    with (base_dir / filename).open("r", encoding="utf-8") as file:
        return json.load(file)


def load_elements(base_dir: Path = BASE_DIR) -> dict[str, Element]:
    raw: dict[str, dict[str, Any]] = load_json("elements.json", base_dir)
    return {
        symbol: Element(
            symbol=symbol,
            name=str(item.get("name", "Desconocido")),
            number=int(item.get("number", 0)),
            mass=item.get("mass", 0),  # se conserva int/float para mostrarlo tal cual
            category=str(item.get("category", "N/A")),
        )
        for symbol, item in raw.items()
    }


def load_table(base_dir: Path = BASE_DIR) -> Table:
    return load_json("table.json", base_dir)


def load_gradients(base_dir: Path = BASE_DIR) -> dict[str, GradientSpec]:
    raw: dict[str, dict[str, Any]] = load_json("colors.json", base_dir)
    return {
        category: GradientSpec(
            begin=str(item.get("begin", "center")),
            end=str(item.get("end", "center")),
            colors=tuple(item.get("colors", [])),
        )
        for category, item in raw.items()
    }


def load_dataset(base_dir: Path = BASE_DIR) -> Dataset:
    """Lee los tres JSON; lanza ``FileNotFoundError`` si falta alguno."""
    return Dataset(load_elements(base_dir), load_table(base_dir), load_gradients(base_dir))
