"""Feats: requirements, what they grant, and their in-game text."""
from __future__ import annotations

from dataclasses import dataclass
from functools import cache

from .. import fsio
from . import paks, progression, text

FEATS = "Feats/Feats.lsx"
DESCRIPTIONS = "Feats/FeatDescriptions.lsx"


@dataclass(frozen=True)
class Feat:
    name: str
    display: str
    description: str
    requirements: str
    passives: list[str]
    selectors: str
    repeatable: bool


def _build() -> list[Feat]:
    desc = {d.attrs.get("FeatId"): d.attrs for d in progression.layered(DESCRIPTIONS, "FeatDescription")}
    out = []
    for f in progression.layered(FEATS, "Feat"):
        a, d = f.attrs, desc.get(f.attrs.get("UUID"), {})
        out.append(Feat(a.get("Name", ""), text.get(d.get("DisplayName")) or a.get("Name", ""),
                        text.get(d.get("Description")), a.get("Requirements", ""),
                        [p for p in a.get("PassivesAdded", "").split(";") if p], a.get("Selectors", ""),
                        a.get("CanBeTakenMultipleTimes") == "true"))
    return sorted(out, key=lambda f: f.display)


@cache
def feats() -> list[Feat]:
    return fsio.cached("feats", [paks.path("Shared.pak"), paks.path("Gustav.pak")], _build)
