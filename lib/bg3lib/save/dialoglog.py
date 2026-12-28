"""The dialogue log kept in the save: who said what, oldest first. Older lines drop out of saves."""
from __future__ import annotations

from dataclasses import dataclass

from ..game import text
from .files import Save

PLAYER = "(you)"


@dataclass(frozen=True)
class Line:
    speaker: str
    text: str


def lines(save: Save) -> list[Line]:
    return [Line(text.get(n.attrs.get("DLogLine_SpeakerName")) or PLAYER, text.get(n.attrs.get("DLogLine_Text")))
            for n in save.nodes if n.name == "DialogLogLine"]
