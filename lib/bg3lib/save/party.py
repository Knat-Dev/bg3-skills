"""Who is in the party, and what each member carries.

An item's saved position equals its holder's, which is how items are matched to who carries them. Items held by NPCs never match, so the
output can't reveal what anyone else carries.
"""
from __future__ import annotations

import re
import struct
from dataclasses import dataclass, field

from ..game import origins
from .files import Save

AVATAR = "avatar (you)"
IN_PARTY = 0x03  # low bits of a party member's first Flags byte
SAME_SPOT = 0.25  # squared distance (m^2) under which an item counts as carried by a character
_SKIP_ITEMS = re.compile(r"Camp_|Underwear")  # camp clothes and underwear: never worth listing


def _pos(v: object) -> tuple[float, float, float] | None:
    return struct.unpack("<3f", v) if isinstance(v, (bytes, bytearray)) and len(v) == 12 else None


@dataclass
class Member:
    name: str
    pos: tuple[float, float, float]
    node: int                                            # index of its Character node
    items: dict[str, int] = field(default_factory=dict)  # stats name -> count


def members(save: Save) -> list[Member]:
    """Party members: characters with player data whose first Flags byte has both low bits set.

    Observed in saves: active party members carry 0x13 there, companions waiting in camp 0x10,
    hirelings and NPCs neither. A member whose template is no origin character is the player's avatar.
    """
    by_template = origins.origins().by_template
    nodes, kids = save.nodes, save.children
    out = []
    for i, n in enumerate(nodes):
        flags = n.attrs.get("Flags")
        if n.name != "Character" or not isinstance(flags, bytes) or flags[0] & IN_PARTY != IN_PARTY:
            continue
        if not any(nodes[k].name == "PlayerData" for k in kids.get(i, [])):
            continue
        if p := _pos(n.attrs.get("Translate")):
            out.append(Member(by_template.get(n.attrs.get("CurrentTemplate") or "", AVATAR), p, i))
    return out


def inventories(save: Save) -> list[Member]:
    party = members(save)
    for n in save.nodes:
        stat, p = n.attrs.get("Stats"), _pos(n.attrs.get("Translate"))
        # Level "" = not placed in a level, i.e. inside some inventory
        if n.name != "Item" or not stat or n.attrs.get("Level") != "" or not p or _SKIP_ITEMS.search(stat):
            continue
        holder = next((m for m in party if sum((x - y) ** 2 for x, y in zip(p, m.pos)) < SAME_SPOT), None)
        if holder:
            holder.items[stat] = holder.items.get(stat, 0) + 1
    return party


def statuses(save: Save, member: Member) -> list[str]:
    """Status ids active on a member when the game saved (buffs, curses, technical markers)."""
    out, stack = [], list(save.children.get(member.node, []))
    while stack:
        k = stack.pop()
        if save.nodes[k].name == "STATUS" and (sid := save.nodes[k].attrs.get("ID")):
            out.append(sid)
        stack.extend(save.children.get(k, []))
    return sorted(set(out))
