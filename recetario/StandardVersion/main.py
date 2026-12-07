"""Recetario Personal con el Estándar UI (``import Standard as stx``), Flet 1.0.3 declarativo.

    python3 main.py        # desde esta carpeta, o: flet run
"""

import sys
from pathlib import Path

import flet as ft

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))  # database, domain, repositories y services, compartidos por ambas interfaces
sys.path.append(str(AQUI.parents[1] / "standard"))  # paquete Standard del repo (al final: standard/main.py no debe tapar el nuestro)

import Standard as stx
from services import create_service
from ui.app import App


def main(page: ft.Page) -> None:
    stx.setup_page(page, "Recetario Personal")
    page.padding = 20
    page.window.min_width = 850
    page.window.min_height = 650
    page.render(App, create_service())


if __name__ == "__main__":
    ft.run(main)
