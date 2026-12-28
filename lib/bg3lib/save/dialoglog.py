"""The dialogue log kept in the save: who said what, oldest first. Older lines drop out of saves."""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass

from ..game import text
from .files import Save

PLAYER = "(you)"
UNKNOWN = "(unknown speaker)"
LINE = "DialogLogLine"
# Party members' names are runtime strings ("ResStr_<n>"), not text handles. The player's own line is the one
# logged with character type 2; companions are named by their portrait icon, e.g. "..._(Icon_Origin_Laezel)".
PLAYER_TYPE = b"\x02"
_ICON = re.compile(r"\(Icon_(?:Origin_)?([A-Za-z]+)\)")


@dataclass(frozen=True)
class Line:
    speaker: str
    text: str


def _raw(v) -> str:
    return v.decode("latin-1") if isinstance(v, bytes) else str(v or "")


def lines(save: Save) -> list[Line]:
    nodes = [n for n in save.nodes if n.name == LINE]
    player_ids = Counter(_raw(n.attrs.get("DLogLine_SpeakerName")) for n in nodes
                         if n.attrs.get("DLogLine_CharacterType") == PLAYER_TYPE)
    player = player_ids.most_common(1)[0][0] if player_ids else None
    out = []
    for n in nodes:
        a = n.attrs
        name = text.get(a.get("DLogLine_SpeakerName"))
        if not name:
            if player is not None and _raw(a.get("DLogLine_SpeakerName")) == player:
                name = PLAYER
            elif m := _ICON.search(a.get("Icon") or ""):
                name = m.group(1)
            else:
                name = UNKNOWN
        out.append(Line(name, text.get(a.get("DLogLine_Text"))))
    return out
