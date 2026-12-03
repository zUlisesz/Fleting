"""Punto de entrada del Estándar UI: abre la galería con todos los controles.

    cd standard && python3 main.py      # o: flet run main.py
"""

import flet as ft

from StandardGallery.standard_components import main

if __name__ == "__main__":
    ft.run(main)
