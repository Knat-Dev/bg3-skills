"""party: who is in the party, their classes and levels, and what is active on them."""
from __future__ import annotations

import argparse

from ..game import progression, templates
from ..save import party, summary
from .common import add_save_args, header, save_from

# Statuses that are engine bookkeeping, not something the player would call a buff or condition.
_TECHNICAL = ("_TECHNICAL", "TRAVELBLOCK_", "_TRACKER", "_RESOURCE", "TAD_PEACE_BREAKER", "HAS_SHOVEL")


def _class_name(internal: str) -> str:
    c = progression.data().classes.get(internal)
    return c.display if c else internal


def cmd_party(a: argparse.Namespace) -> None:
    save = save_from(a)
    s = summary.summary(save)
    header(save, f"active party ({', '.join(s.difficulty) or 'difficulty unknown'}; game {s.game_version}). "
                 "Classes in the order taken; per-class levels are not in the save summary")
    for h in s.party:
        classes = " + ".join(f"{_class_name(m)} ({_class_name(sub)})" if sub else _class_name(m) for m, sub in h.classes)
        print(f"- {('you' if h.origin == 'Generic' else h.origin)}: level {h.level} {h.race}, {classes}, {h.xp_total} XP")
    print("\nactive statuses (engine markers hidden; --all shows them):")
    for m in party.members(save):
        ids = [i for i in party.statuses(save, m) if a.all or not any(t in i for t in _TECHNICAL)]
        shown = [f"{n} [{i}]" if (n := templates.display_name(i)) != i else i for i in ids]
        print(f"  {m.name}: {', '.join(shown) or '-'}")


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("party", help="party classes, levels and active statuses from a save")
    add_save_args(p)
    p.add_argument("--all", action="store_true", help="include engine bookkeeping statuses")
    p.set_defaults(run=cmd_party)
