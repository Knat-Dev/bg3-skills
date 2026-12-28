"""What each active party member wears and carries, from the save's entity snapshot (formats/lsmf.py).

A character owns two inventories: the bag and the equipment, whose inventory type is EQUIPMENT and whose members
sit at their equipment slot. Containers in the bag (pouches, backpacks) own inventories too, so carried items are
found by walking down from the character. Checked against saves where one ring moved between a slot and the bag.

The snapshot names an item only by its template, which a few items share (gold, rope, a plain spear and a unique
one). Its item list follows the order of Globals.lsf's Item nodes apart from a few moved runs, so the two lists
are aligned by template and each item takes the stats of the node it lines up with.
"""
from __future__ import annotations

import difflib
import struct
from collections import Counter
from dataclasses import dataclass, field

from ..formats import lsmf
from ..formats.lsf import Node

# Public/Shared/Stats/Generated/Structure/Base/ValueLists.txt, valuelist "Itemslot", in value order
SLOTS = ("Helmet", "Breast", "Cloak", "Melee Main Weapon", "Melee Offhand Weapon", "Ranged Main Weapon",
         "Ranged Offhand Weapon", "Ring", "Underwear", "Boots", "Gloves", "Amulet", "Ring2", "Wings", "Horns",
         "Overhead", "MusicalInstrument", "VanityBody", "VanityBoots")
EQUIPMENT = 1  # game.inventory.v3.Type of an equipment inventory (DataComponent points at it); bags and containers are 0
MAX_DEPTH = 8  # containers inside containers

PLAYER = "game.v0.PlayerComponent"
TEMPLATE = "game.templates.v0.TemplateComponent"
ITEM = "game.item.v0.ItemComponent"
OWNER = "game.inventory.v0.OwnerComponent"
MEMBER = "game.inventory.v0.MemberComponent"
DATA = "game.inventory.v4.DataComponent"
STORY = "game.item.v0.IsStoryItemComponent"  # traders refuse these; same items as Flags bit 0x20000 on Item nodes


@dataclass(frozen=True)
class Item:
    stats: str
    template: str
    story: bool = False                   # traders refuse it
    inside: tuple["Item", ...] = ()       # the containers it sits in, outermost first; () = loose in the bag


@dataclass
class Holding:
    worn: dict[str, Item] = field(default_factory=dict)    # slot -> item
    carried: Counter = field(default_factory=Counter)      # Item -> count, worn items not included


def slot_name(i: int) -> str:
    return SLOTS[i] if 0 <= i < len(SLOTS) else f"slot {i}"


def blob(nodes: list[Node]) -> bytes | None:
    return next((n.attrs.get("NewAge") for n in nodes if n.name == "NewAge"), None)


def _stats_by_entity(b: lsmf.Blob, templates: dict[int, str], nodes: list[Node]) -> dict[int, str]:
    items = [n for n in nodes if n.name == "Item" and "CurrentTemplate" in n.attrs]
    ents = b.entities_with(ITEM)
    mine = [templates.get(e) for e in ents]
    theirs = [n.attrs["CurrentTemplate"] for n in items]
    out: dict[int, str] = {}
    for blk in difflib.SequenceMatcher(None, mine, theirs, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            out[ents[blk.a + k]] = items[blk.b + k].attrs.get("Stats") or ""
    by_template: dict[str, set[str]] = {}
    for n in items:
        by_template.setdefault(n.attrs["CurrentTemplate"], set()).add(n.attrs.get("Stats") or "")
    for e, t in zip(ents, mine):  # left out of the alignment: fall back to the template when it is unambiguous
        if e not in out and t and len(by_template.get(t, ())) == 1:
            out[e] = next(iter(by_template[t]))
    return out


def holdings(nodes: list[Node]) -> dict[str, Holding]:
    """Character template id -> what they wear and carry, for each active party member.

    Raises ValueError when the save has no snapshot or its layout isn't the one this reads."""
    data = blob(nodes)
    if not isinstance(data, bytes):
        raise ValueError("save has no NewAge snapshot")
    b = lsmf.Blob(data)
    templates = {e: b.string(*struct.unpack_from("<QQ", r)) for e, r in b.component(TEMPLATE).items()}
    stats = _stats_by_entity(b, templates, nodes)
    owners = b.component(OWNER)
    story = set(b.entities_with(STORY)) if any(t.name == STORY for t in b.types) else set()
    kinds = {}
    for inv, r in b.component(DATA).items():
        ref = struct.unpack_from("<Q", r)[0]
        kinds[inv] = b.u64(ref) if ref != lsmf.NONE else None
    members: dict[int, list[tuple[int, int]]] = {}
    for item, r in b.component(MEMBER).items():
        ref = struct.unpack_from("<Q", r)[0]
        inv, slot = b.entity_at(b.u64(ref)), struct.unpack_from("<q", b.data, ref + lsmf.BASE + 8)[0]
        members.setdefault(inv, []).append((slot, item))

    def inventories(owner: int) -> list[int]:
        if owner not in owners:
            return []
        start, end, _primary = struct.unpack_from("<QQQ", owners[owner])
        return [i for i in (b.entity_at(ref) for ref in b.u64s(start, end)) if i is not None]

    def walk(owner: int, h: Holding, inside: tuple[Item, ...]) -> None:
        for inv in inventories(owner):
            worn = not inside and kinds.get(inv) == EQUIPMENT
            for slot, entity in sorted(members.get(inv, [])):
                template = templates.get(entity, "")
                item = Item(stats.get(entity) or f"?{template}", template, entity in story, inside)
                if worn:
                    h.worn[slot_name(slot)] = item
                else:
                    h.carried[item] += 1
                if len(inside) < MAX_DEPTH:
                    walk(entity, h, inside + (item,))

    out = {}
    for ch in b.entities_with(PLAYER):
        h = Holding()
        walk(ch, h, ())
        out[templates.get(ch, "")] = h
    return out
