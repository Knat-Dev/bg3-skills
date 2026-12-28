"""The game's packages and the subset of their contents each domain reads."""
from __future__ import annotations

import re
from functools import cache
from pathlib import Path

from .. import config
from ..formats.lspk import Entry, Package

# Content packages, in load order: later ones override earlier ones. GustavX holds patch 8 and later content
# (new subclasses, their spells and items).
CONTENT_PAKS = ("Shared.pak", "Gustav.pak", "GustavX.pak")
# Modules inside them, in load order, for files that each module may override (Public/<module>/...).
MODULES = (("Shared.pak", "Shared"), ("Shared.pak", "SharedDev"), ("Gustav.pak", "Gustav"),
           ("Gustav.pak", "GustavDev"), ("GustavX.pak", "GustavX"))
_HONOUR = re.compile(r"/Honour[^/]*/")
STORY_PAK = "Gustav.pak"
ENGLISH_PAK = "Localization/English.pak"
ENGLISH_LOCA = "Localization/English/english.loca"


def path(name: str) -> Path:
    return config.data_dir() / name


@cache
def package(name: str) -> Package:
    return Package(path(name))


def balanced(entry: Entry) -> bool:
    """Honour mode ships overrides under Public/Honour/ and Public/HonourX/; every other difficulty ignores them."""
    return not _HONOUR.search(entry.name)


def content_paths() -> list[Path]:
    return [path(p) for p in CONTENT_PAKS]
