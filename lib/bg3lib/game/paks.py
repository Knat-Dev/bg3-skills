"""The game's packages and the subset of their contents each domain reads."""
from __future__ import annotations

from functools import cache
from pathlib import Path

from .. import config
from ..formats.lspk import Entry, Package

# Content packages, in load order: later ones override earlier ones.
STAT_PAKS = ("Shared.pak", "Gustav.pak")
STORY_PAK = "Gustav.pak"
ENGLISH_PAK = "Localization/English.pak"
ENGLISH_LOCA = "Localization/English/english.loca"


def path(name: str) -> Path:
    return config.data_dir() / name


@cache
def package(name: str) -> Package:
    return Package(path(name))


def balanced(entry: Entry) -> bool:
    """Honour mode ships overrides under Public/Honour/; every other difficulty ignores them."""
    return "/Honour/" not in entry.name
