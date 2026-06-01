"""User configuration loading and writing.

Config stored in ~/.config/devboard/config.toml. Creates a default file on
first launch. Reads via tomllib (stdlib 3.11+) with tomli as fallback.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

# tomllib is stdlib from Python 3.11; fall back to tomli on older versions.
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
    """Resolved application configuration."""

    city: str
    todos_path: Path


def ensure_default_config() -> None:
    """Create CONFIG_DIR and CONFIG_PATH with DEFAULT_CONFIG_TOML if absent.

    Idempotent: does nothing if the file already exists.
    """
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if not CONFIG_PATH.exists():
        CONFIG_PATH.write_text(DEFAULT_CONFIG_TOML, encoding="utf-8")


def load_config() -> Config:
    """Load config (creating defaults if necessary) and return a Config object.

    - Calls ensure_default_config().
    - Parses the TOML file.
    - Resolves todos_path via expanduser().

    Tolerant of missing keys: falls back to defaults (city="Paris", default
    todos path) instead of raising KeyError.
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
