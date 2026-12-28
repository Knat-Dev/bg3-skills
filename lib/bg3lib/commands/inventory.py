"""inv: what each party member wears and carries."""
from __future__ import annotations

import argparse

from ..game import stats, templates
from ..save import party
from .common import add_save_args, header, save_from

KINDS = ("all", "Armor", "Weapon", "Object")


def _kind(s: str) -> str:
    return stats.entries().get(s, {}).get("__type", "")


def _story_note(story: int, count: int) -> str:
    if not story:
        return ""
    return "  ** story item, can't sell **" if story >= count else f"  ** {story} of {count} are story items, can't sell **"


def cmd_inv(a: argparse.Namespace) -> None:
    save = save_from(a)
    floor = stats.RARITY[a.min]
    held = party.inventories(save)
    known = all(m.worn is not None for m in held)
    header(save, ("what each party member wears (every rarity) and carries" if known else
                  "what each party member wears and carries (worn gear could NOT be told apart for members marked below)")
           + f"; carried rarity >= {a.min}; camp chest not included")
    for m in held:
        print(f"\n## {m.name}")
        if m.worn is not None:
            print("  worn:")
            for slot, s in m.worn.items():
                if a.kind == "all" or _kind(s) == a.kind:
                    print(f"    {slot:21} {templates.display_name(s)}  ({stats.rarity(s)})  [{s}]")
            print("  carried:")
        else:
            print("  (worn gear unknown: these items are worn or carried)")
        rows = []
        for s, count in m.items.items():
            r = stats.rarity(s)
            if stats.RARITY.get(r, 0) < floor or (a.kind != "all" and _kind(s) != a.kind):
                continue
            rows.append((-stats.RARITY.get(r, 0), stats.field(s, "Slot") or "-", templates.display_name(s), r, s, count))
        if not rows:
            print(f"    (nothing at {a.min} or above)")
        for _, slot, name, r, s, count in sorted(rows):
            print(f"    {r:9} {slot:20} {name}{f' x{count}' if count > 1 else ''}  [{s}]"
                  + _story_note(m.story.get(s, 0), count))


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("inv", help="what each party member wears and carries in a save")
    add_save_args(p)
    p.add_argument("--min", default="Uncommon", choices=stats.RARITY, help="lowest rarity shown")
    p.add_argument("--kind", default="all", choices=KINDS)
    p.set_defaults(run=cmd_inv)
