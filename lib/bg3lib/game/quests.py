"""Quest prototypes: each quest's title and the journal text of every step."""
from __future__ import annotations

from dataclasses import dataclass
from functools import cache

from .. import fsio
from ..formats import lsx
from . import paks

PROTOTYPES = "Mods/GustavDev/Story/Journal/quest_prototypes.lsx"


@dataclass(frozen=True)
class Quest:
    id: str
    title: str | None      # text handle
    category: str | None
    parent: str | None
    steps: dict[str, str]  # step id -> description handle


def _build() -> dict[str, Quest]:
    out = {}
    for q in lsx.nodes(paks.package(paks.STORY_PAK).read(PROTOTYPES), "Quest"):
        a = q.attrs
        steps = {s.attrs["ID"]: s.attrs.get("Description") for s in q.walk() if s.id == "QuestStep"}
        out[a["QuestID"]] = Quest(a["QuestID"], a.get("QuestTitle"), a.get("CategoryID"), a.get("ParentQuestID"), steps)
    return out


@cache
def quests() -> dict[str, Quest]:
    return fsio.cached("quests", [paks.path(paks.STORY_PAK)], _build)
