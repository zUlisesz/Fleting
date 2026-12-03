"""Vistas compartidas por todos los routers de `utils/router`.

Son solo el *contenido* de cada pantalla. Cada router aporta su propio marco
(barra superior, rail, AppBar…), de modo que las mismas vistas sirven en todos.
"""

from .about import AboutView, NotFoundView
from .data import NAV_ITEMS, PRODUCTS, NavItem, Product, load_product
from .home import HomeView
from .product_detail import ProductDetailView
from .products import ProductCard, ProductsView
from .widgets import SEED

__all__ = [
    "AboutView", "HomeView", "NAV_ITEMS", "NavItem", "NotFoundView", "PRODUCTS",
    "Product", "ProductCard", "ProductDetailView", "ProductsView", "SEED",
    "load_product",
]
