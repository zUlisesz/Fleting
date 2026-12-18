"""Tabla Periódica e Ingeniería de Materiales."""
import flet as ft
from app import App
from data import load_dataset

def main(page: ft.Page) -> None:
    page.theme_mode = ft.ThemeMode.DARK
    page.title = "Tabla Periódica e Ingeniería de Materiales"
    page.scroll = ft.ScrollMode.ADAPTIVE
    page.padding = 30

    try:
        dataset = load_dataset()
    except FileNotFoundError as error:
        page.add(
            ft.Text(
                value = f"Error crítico: No se encontró el archivo {error.filename}", 
                color="red", 
                size=20
            )
        )
        return

    page.render(App, dataset)

if __name__ == "__main__": ft.run(main)
