"""The quest journal as the player has reached it. Only reached steps are read, so nothing ahead can leak."""
from __future__ import annotations

from dataclasses import dataclass

from ..game import quests, text
from .files import Save


@dataclass
class Entry:
    quest_id: str
    title: str
    category: str
    closed: bool
    steps: list[str]  # journal text of each reached step, in save order


def entries(save: Save) -> list[Entry]:
    nodes, kids, protos = save.nodes, save.children, quests.quests()
    out = []
    for i, n in enumerate(nodes):
        if n.name != "QuestsProgress" or not (qid := n.attrs.get("MapKey")):
            continue
        quest_idx = next((c for mv in kids.get(i, []) for c in kids.get(mv, []) if nodes[c].name == "Quest"), None)
        if quest_idx is None:
            continue
        reached = [nodes[c].attrs.get("Object") for c in kids.get(quest_idx, []) if nodes[c].name == "QuestVisitedSteps"]
        proto = protos.get(qid)
        steps: list[str] = []
        for step in reached:
            t = text.get(proto.steps.get(step)) if proto else ""
            if t and t not in steps:
                steps.append(t)
        out.append(Entry(qid, (text.get(proto.title) if proto else "") or qid, (proto.category if proto else "") or "",
                         nodes[quest_idx].attrs.get("QuestDisabled") is True, steps))
    return sorted(out, key=lambda e: (e.closed, e.category, e.title))
