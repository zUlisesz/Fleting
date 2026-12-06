"""Punto de entrada de Balance.
    python3 -m finanzas.main     # desde la carpeta que contiene `finanzas/`
"""

import sqlite3
import flet as ft

from . import Standard as stx
from .app import App
from .repositorio import Repositorio, ruta_por_defecto


def main(page: ft.Page) -> None:
    stx.setup_page(page, "Balance · Flujo de efectivo")
    page.vertical_alignment = ft.MainAxisAlignment.START
    page.window.width = 960

    try:
        repo = Repositorio(ruta_por_defecto())
    except (OSError, sqlite3.Error) as error:
        page.add(stx.Text(f"No se pudo abrir el almacenamiento: {error}", color=stx.ERROR))
        return
    page.render(App, repo)


if __name__ == "__main__":
    ft.run(main)
