"""SaveInfo.json: the game's own summary of a save (party classes, levels, race, difficulty)."""
from __future__ import annotations

import json
from dataclasses import dataclass

from .. import fsio
from ..formats.lspk import Package
from .files import Save

SAVE_INFO = "SaveInfo.json"


@dataclass(frozen=True)
class Hero:
    origin: str                       # "Generic" for the player's own character
    race: str
    level: int
    classes: list[tuple[str, str]]    # (class, subclass), in the order taken
    xp_total: int


@dataclass(frozen=True)
class Summary:
    party: list[Hero]
    difficulty: list[str]
    game_version: str


def summary(save: Save) -> Summary:
    j = json.loads(Package(fsio.copy_save(save.original)).read(SAVE_INFO))
    party = [Hero(c.get("Origin", "?"), c.get("Race", "?"), int(c.get("Level", 0)),
                  [(k.get("Main", ""), k.get("Sub", "")) for k in c.get("Classes", [])],
                  int(c.get("Experience Points (Total)", 0)))
             for c in j.get("Active Party", {}).get("Characters", [])]
    return Summary(party, j.get("Difficulty", []), j.get("Game Version", ""))
