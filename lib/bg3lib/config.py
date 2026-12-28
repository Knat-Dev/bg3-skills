"""Where things are. The single source of truth for every path the tool uses.

Resolution order for each setting: environment variable, then the user's config file,
then a platform default. Nothing else in the package may build these paths.

    BG3_DATA_DIR    the game's Data folder (holds Shared.pak, Gustav.pak, GustavX.pak, Localization/)
    BG3_SAVES_DIR   the Story savegames folder (one sub-folder per save)
    BG3_CACHE_DIR   the only folder this tool writes to
    BG3_CHARACTER   default save-folder prefix (the playthrough's character), optional
    BG3_PROFILE_DIR the player's profile and spoiler policy (written by Claude, read by every skill)

Config file: $XDG_CONFIG_HOME/bg3-skills/config.toml (or %APPDATA%\\bg3-skills\\config.toml):

    data_dir = "~/.steam/steam/steamapps/common/Baldurs Gate 3/Data"
    saves_dir = "..."
    cache_dir = "~/.cache/bg3-skills"
    character = "Tav"
    profile_dir = "~/.config/bg3-skills/profiles"
"""
from __future__ import annotations

import os
import sys
import tomllib
from functools import cache
from pathlib import Path

APP = "bg3-skills"
STEAM_APP_ID = "1086940"
_SAVES_TAIL = Path("Larian Studios", "Baldur's Gate 3", "PlayerProfiles", "Public", "Savegames", "Story")
_PROTON_PREFIX = Path("steamapps", "compatdata", STEAM_APP_ID, "pfx", "drive_c", "users", "steamuser",
                      "AppData", "Local")


class ConfigError(SystemExit):
    """A path the tool needs is missing; the message says how to set it."""


def _config_home() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return base / APP


def _config_file() -> Path:
    return _config_home() / "config.toml"


def _cache_default() -> Path:
    if sys.platform == "win32":
        return Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / APP / "cache"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Caches" / APP
    return Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / APP


def _steam_roots() -> list[Path]:
    home = Path.home()
    if sys.platform == "win32":
        return [Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Steam"]
    if sys.platform == "darwin":
        return [home / "Library" / "Application Support" / "Steam"]
    return [home / ".steam" / "steam", home / ".local" / "share" / "Steam",
            home / ".var" / "app" / "com.valvesoftware.Steam" / ".local" / "share" / "Steam"]


def _data_candidates() -> list[Path]:
    game = Path("steamapps", "common", "Baldurs Gate 3")
    if sys.platform == "darwin":
        return [r / game / "Baldur's Gate 3.app" / "Contents" / "Data" for r in _steam_roots()]
    return [r / game / "Data" for r in _steam_roots()]


def _saves_candidates() -> list[Path]:
    if sys.platform == "win32":
        return [Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / _SAVES_TAIL]
    if sys.platform == "darwin":
        return [Path.home() / "Documents" / _SAVES_TAIL]
    return [r / _PROTON_PREFIX / _SAVES_TAIL for r in _steam_roots()]


def _pick(env: str, file_value: str | None, candidates: list[Path], what: str) -> Path:
    if os.environ.get(env):
        return Path(os.environ[env]).expanduser()
    if file_value:
        return Path(file_value).expanduser()
    for c in candidates:
        if c.is_dir():
            return c
    tried = "\n  ".join(str(c) for c in candidates)
    raise ConfigError(f"Can't find {what}. Set {env} or add it to {_config_file()}.\nTried:\n  {tried}")


@cache
def _file() -> dict:
    path = _config_file()
    if not path.is_file():
        return {}
    with path.open("rb") as f:
        return tomllib.load(f)


# Each path resolves on first use, so a command that never touches saves never needs a saves folder.
@cache
def data_dir() -> Path:
    return _pick("BG3_DATA_DIR", _file().get("data_dir"), _data_candidates(), "the game's Data folder")


@cache
def saves_dir() -> Path:
    return _pick("BG3_SAVES_DIR", _file().get("saves_dir"), _saves_candidates(), "the savegames folder")


@cache
def cache_dir() -> Path:
    v = os.environ.get("BG3_CACHE_DIR") or _file().get("cache_dir")
    return Path(v).expanduser() if v else _cache_default()


def character() -> str:
    return os.environ.get("BG3_CHARACTER") or _file().get("character", "")


@cache
def profile_dir() -> Path:
    v = os.environ.get("BG3_PROFILE_DIR") or _file().get("profile_dir")
    return Path(v).expanduser() if v else _config_home() / "profiles"
