"""Origin characters (companions): ids used by approval and by save characters."""
from __future__ import annotations

import re
from dataclasses import dataclass
from functools import cache

from .. import fsio
from . import paks

# Base first, then the Dev layer, which overrides it (Karlach, for one, is only in the base file).
LAYERS = ("Public/Gustav/Origins/Origins.lsx", "Public/GustavDev/Origins/Origins.lsx")


def _attr(block: str, key: str) -> str | None:
    m = re.search(rf'id="{key}" type="\w+" value="([^"]+)"', block)
    return m.group(1) if m else None


@dataclass(frozen=True)
class Origins:
    by_uuid: dict[str, str]       # Origin UUID (approval reactions) -> name
    by_template: dict[str, str]   # GlobalTemplate (save characters' CurrentTemplate) -> name


def _build() -> Origins:
    p = paks.package(paks.STORY_PAK)
    by_uuid, by_template = {}, {}
    blocks = [b for layer in LAYERS for b in p.read(layer).decode("utf-8", "replace").split('<node id="Origin">')[1:]]
    for block in blocks:
        name = _attr(block, "Name")
        if not name:
            continue
        if u := _attr(block, "UUID"):
            by_uuid[u] = name
        if g := _attr(block, "GlobalTemplate"):
            by_template[g] = name
    return Origins(by_uuid, by_template)


@cache
def origins() -> Origins:
    return fsio.cached("origins", [paks.path(paks.STORY_PAK)], _build)
