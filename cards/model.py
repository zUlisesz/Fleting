"""Generación de perfiles de usuario falsos"""
import base64
import random
from functools import lru_cache
from pathlib import Path
from typing import TypedDict

from faker import Faker

ASSETS_DIR = Path(__file__).resolve().parent / "assets"
AVATAR_COUNT = 6
AVATARS = tuple(
    f"/{gender}_{index}.png"
    for gender in ("woman", "man")
    for index in range(1, AVATAR_COUNT + 1)
)

class User(TypedDict):
    name: str
    phone: str
    avatar: str
    address: str


@lru_cache(maxsize=None)
def avatar_base64(avatar: str) -> str:
    """Contenido del PNG del avatar en base64, para ``ft.Image(src=...)``.

    Se lee del disco en vez de servirlo con ``assets_dir``: así las imágenes cargan
    igual con ``python3 main.py`` que con ``flet run``, en escritorio o web, desde
    cualquier carpeta.
    """
    if avatar not in AVATARS:
        raise ValueError("El avatar no pertenece al catálogo disponible.")
    return base64.b64encode((ASSETS_DIR / avatar.lstrip("/")).read_bytes()).decode("ascii")


def available_avatars(random_source: random.Random | None = None) -> list[str]:
    """Return one shuffled cycle containing every available avatar."""
    avatars = list(AVATARS)
    (random_source or random).shuffle(avatars)
    return avatars


def make_user(avatar: str, generator: Faker) -> User:
    """Create a user whose name matches the gender represented by its avatar."""
    if avatar not in AVATARS:
        raise ValueError("El avatar no pertenece al catálogo disponible.")
    if avatar.startswith("/woman_"):
        first_name = generator.first_name_female()
    else:
        first_name = generator.first_name_male()
    return {
        "name": f"{first_name} {generator.last_name()} {generator.last_name()}",
        "phone": generator.phone_number(),
        "avatar": avatar,
        "address": generator.address(),
    }


def generate_users(count: int = 5, *, seed: int | None = None) -> list[User]:
    """Generate users with repeatable data when an optional seed is provided."""
    if type(count) is not int or count < 0:
        raise ValueError("El número de usuarios no puede ser negativo.")

    users: list[User] = []
    avatars: list[str] = []
    random_source = random.Random(seed) if seed is not None else None
    generator = Faker("es")
    if seed is not None:
        generator.seed_instance(seed)
    for _ in range(count):
        if not avatars:
            avatars = available_avatars(random_source)
        users.append(make_user(avatars.pop(), generator))
    return users
