"""Dialogue files: find the dialogue holding a line, and walk its tree."""
from __future__ import annotations

import json
from dataclasses import dataclass
from functools import cache

from .. import fsio
from ..formats.loca import HANDLE
from . import approvals, paks, text

DIALOG_DIR = "/Story/Dialogs/"
PLAYER_NODES = ("TagQuestion", "ActiveRoll")


def _build_index() -> dict[str, list[str]]:
    p = paks.package(paks.STORY_PAK)
    index: dict[str, list[str]] = {}
    for e in p.entries:
        if DIALOG_DIR in e.name and e.name.endswith(".lsj"):
            for h in set(HANDLE.findall(p.read(e))):
                index.setdefault(h.decode(), []).append(e.name)
    return index


@cache
def index() -> dict[str, list[str]]:
    """text handle -> dialogue files that use it (built once, a minute or two)"""
    return fsio.cached("dialog_index", [paks.path(paks.STORY_PAK)], _build_index)


def _flags(groups: list) -> list[tuple[str, str, object]]:
    return [(g.get("type", {}).get("value"), f["UUID"]["value"], f.get("value", {}).get("value"))
            for fg in groups for g in fg.get("flaggroup", []) for f in g.get("flag", [])]


@dataclass
class DNode:
    uuid: str
    kind: str            # constructor: TagQuestion (player line), TagAnswer, ActiveRoll, RollResult, Jump...
    text: str
    children: list[str]
    approval: str | None  # approvals.describe() of its reaction
    checks: list          # (type, flag uuid, value) the node requires
    sets: list            # (type, flag uuid, value) the node sets
    roll: dict            # Skill / Ability / RollType when it is a roll
    handles: set


def _node(raw: dict) -> DNode:
    h = None
    for tl in raw.get("TaggedTexts", []):
        for t in tl.get("TaggedText", []):
            for tc in t.get("TagTexts", []):
                for tt in tc.get("TagText", []):
                    h = h or tt.get("TagText", {}).get("handle")
    roll = {k: raw[k]["value"] for k in ("Skill", "Ability", "RollType", "Advantage") if isinstance(raw.get(k), dict)}
    return DNode(
        uuid=raw["UUID"]["value"],
        kind=raw["constructor"]["value"],
        text=text.get(h) if h else "",
        children=[c["UUID"]["value"] for ch in raw.get("children", []) for c in ch.get("child", [])],
        approval=approvals.describe(raw.get("ApprovalRatingID", {}).get("value")),
        checks=_flags(raw.get("checkflags", [])),
        sets=_flags(raw.get("setflags", [])),
        roll=roll,
        handles={m.decode() for m in HANDLE.findall(json.dumps(raw).encode())},
    )


@dataclass
class Dialog:
    path: str
    nodes: dict[str, DNode]

    def holding(self, handles: set[str]) -> list[DNode]:
        return [n for n in self.nodes.values() if n.handles & handles]

    def player_lines(self) -> list[DNode]:
        return [n for n in self.nodes.values() if n.kind in PLAYER_NODES]


def load(path: str) -> Dialog:
    raw = json.loads(paks.package(paks.STORY_PAK).read(path))
    nodes = [_node(n) for n in raw["save"]["regions"]["dialog"]["nodes"][0]["node"]]
    return Dialog(path, {n.uuid: n for n in nodes})


def files_with_line(line: str) -> tuple[set[str], list[str]]:
    """(matching text handles, dialogue files containing any of them)"""
    hs = {h for h, _t in text.search(line)}
    return hs, sorted({f for h in hs for f in index().get(h, [])})
