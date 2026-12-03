"""Estándar UI — un solo estilo para los controles nativos de Flet 1.0.3 del repositorio.

    import flet as ft
    import Standard as stx

    def main(page: ft.Page):
        stx.setup_page(page, "Mi app")       # tema claro y oscuro para todos los controles
        page.render(App)
"""

from .tokens import *  # noqa: F401,F403  (paletas, roles, fuentes, helpers)
from .tokens import build_theme, set_dark, setup_page
from .visual import (
    AppBar, Avatar, AvatarGroup, Badge, Brand, Button, Card, CategoryDot, Chip, DataTable, IconBadge, IconButton,
    InfoStrip, ListItem, Modal, ModalBody, NavBar, NavItem, NavRail, ProgressBar, ProgressRing, Skeleton, StatCard,
    Swatch, TableColumn, ToastBody, show_toast,
)
from .functional import (
    Checkbox, ChipGroup, DarkModeSwitch, Input, Option, Radio, Segmented, Select, Slider, Switch,
)

__version__ = "0.1.0b1"
