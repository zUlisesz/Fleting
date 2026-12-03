"""Datos de ejemplo y destinos de navegación compartidos por todos los routers."""

from dataclasses import dataclass

import flet as ft


@dataclass(frozen=True)
class Product:
    id: str
    name: str
    tagline: str
    price: float
    rating: float
    icon: ft.IconData
    colors: tuple[str, str]  # degradado de la portada
    specs: tuple[tuple[str, str], ...]


PRODUCTS: dict[str, Product] = {
    p.id: p
    for p in (
        Product(
            "1", "Teclado mecánico", "Switches táctiles y teclas PBT", 89.9, 4.7,
            ft.Icons.KEYBOARD, (ft.Colors.INDIGO_400, ft.Colors.PURPLE_300),
            (("Layout", "75 %"), ("Conexión", "USB-C / BT 5.1"), ("Batería", "4000 mAh")),
        ),
        Product(
            "2", "Monitor 27\"", "IPS 4K con 99 % sRGB", 249.0, 4.5,
            ft.Icons.MONITOR, (ft.Colors.TEAL_400, ft.Colors.CYAN_300),
            (("Resolución", "3840 × 2160"), ("Refresco", "60 Hz"), ("Puertos", "HDMI · DP · USB-C")),
        ),
        Product(
            "3", "Audífonos", "Cancelación de ruido activa", 59.5, 4.3,
            ft.Icons.HEADPHONES, (ft.Colors.PINK_400, ft.Colors.ORANGE_300),
            (("Autonomía", "30 h"), ("Peso", "250 g"), ("Códec", "AAC · LDAC")),
        ),
        Product(
            "4", "Ratón ergonómico", "Vertical, 6 botones", 39.0, 4.1,
            ft.Icons.MOUSE, (ft.Colors.AMBER_600, ft.Colors.LIME_300),
            (("Sensor", "8000 DPI"), ("Conexión", "2.4 GHz"), ("Peso", "95 g")),
        ),
    )
}


@dataclass(frozen=True)
class NavItem:
    label: str
    path: str
    icon: ft.IconData
    selected_icon: ft.IconData
    exact: bool = False  # True: solo activo con la ruta exacta ("/")


NAV_ITEMS = (
    NavItem("Inicio", "/", ft.Icons.HOME_OUTLINED, ft.Icons.HOME_ROUNDED, exact=True),
    NavItem("Productos", "/products", ft.Icons.SHOPPING_BAG_OUTLINED, ft.Icons.SHOPPING_BAG),
    NavItem("Acerca de", "/about", ft.Icons.INFO_OUTLINE, ft.Icons.INFO),
)


def load_product(params: dict[str, str]) -> Product | None:
    """Loader de ruta: recibe los parámetros y devuelve el producto (o None)."""
    return PRODUCTS.get(params.get("pid", ""))
