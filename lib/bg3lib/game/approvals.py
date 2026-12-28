"""Approval reactions: which companions a dialogue node pleases or annoys, and by how much."""
from __future__ import annotations

import re
from functools import cache

from .. import fsio
from . import origins, paks

# Base first, then the Dev layer, which overrides it.
_LAYERS = ("Public/Gustav/ApprovalRatings/Reactions/", "Public/GustavDev/ApprovalRatings/Reactions/")
_TOP = re.compile(r'id="UUID" type="guid" value="([0-9a-f-]+)"')
_PAIR = re.compile(r'id="id" type="guid" value="([0-9a-f-]+)"\s*/>\s*<attribute id="value" type="int32" value="(-?\d+)"')
NULL = "00000000-0000-0000-0000-000000000000"


def _build() -> dict[str, list[tuple[str, int]]]:
    p = paks.package(paks.STORY_PAK)
    react: dict[str, list[tuple[str, int]]] = {}
    for layer in _LAYERS:
        for e in p.entries:
            if e.name.startswith(layer) and e.name.endswith(".lsx"):
                t = p.read(e).decode("utf-8", "replace")
                if m := _TOP.search(t):
                    react[m.group(1)] = [(i, int(v)) for i, v in _PAIR.findall(t)]
    return react


@cache
def reactions() -> dict[str, list[tuple[str, int]]]:
    return fsio.cached("approvals", [paks.path(paks.STORY_PAK)], _build)


def describe(reaction_id: str | None) -> str | None:
    """'Laezel +1, Minthara +1', 'none (all 0)', or None when the node has no reaction."""
    if not reaction_id or reaction_id == NULL:
        return None
    values = reactions().get(reaction_id)
    if values is None:
        # Checked every pak: some dialogue nodes point at reactions the game doesn't ship.
        return f"none (reaction {reaction_id[:8]} is not in the game data)"
    who = origins.origins().by_uuid
    nonzero = [f"{who.get(i, i[:8])} {v:+d}" for i, v in values if v]
    return ", ".join(nonzero) if nonzero else "none (all 0)"
