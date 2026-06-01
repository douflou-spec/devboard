"""Chargement / écriture de la configuration utilisateur.

PHASE 1 du PLAN.md.

Config stockée dans ~/.config/devboard/config.toml. Crée un fichier par défaut
au premier lancement. Lecture via tomllib (3.11+) ou tomli (fallback).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

# tomllib est stdlib à partir de 3.11 ; sinon fallback sur tomli.
try:
    import tomllib  # type: ignore[import-not-found]
except ModuleNotFoundError:  # Python < 3.11
    import tomli as tomllib  # type: ignore[no-redef]


CONFIG_DIR: Path = Path.home() / ".config" / "devboard"
CONFIG_PATH: Path = CONFIG_DIR / "config.toml"

DEFAULT_CONFIG_TOML: str = """\
[weather]
city = "Paris"

[todos]
path = "~/.config/devboard/todos.json"
"""


@dataclass
class Config:
    """Configuration applicative résolue."""

    city: str
    todos_path: Path


def ensure_default_config() -> None:
    """Crée CONFIG_DIR et CONFIG_PATH avec DEFAULT_CONFIG_TOML s'ils n'existent pas.

    Idempotent : ne fait rien si le fichier existe déjà.
    """
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if not CONFIG_PATH.exists():
        CONFIG_PATH.write_text(DEFAULT_CONFIG_TOML, encoding="utf-8")


def load_config() -> Config:
    """Charge la config (en créant la config par défaut si nécessaire) -> Config.

    - Appelle ensure_default_config().
    - Parse le TOML.
    - Résout todos_path avec expanduser().

    Tolérant aux clés manquantes : retombe sur les valeurs par défaut
    (city="Paris", todos.path par défaut) plutôt que de lever une KeyError.
    """
    ensure_default_config()

    with CONFIG_PATH.open("rb") as fh:
        data = tomllib.load(fh)

    weather = data.get("weather", {})
    todos = data.get("todos", {})

    city = weather.get("city", "Paris")
    raw_todos_path = todos.get("path", "~/.config/devboard/todos.json")
    todos_path = Path(raw_todos_path).expanduser()

    return Config(city=city, todos_path=todos_path)
