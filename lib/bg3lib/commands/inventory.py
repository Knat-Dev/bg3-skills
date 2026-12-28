"""inv: what each party member wears and carries."""
from __future__ import annotations

import argparse
from collections import Counter

from ..game import stats, templates
from ..save import party
from ..save.equipment import Item
from .common import add_save_args, header, save_from

KINDS = ("all", "Armor", "Weapon", "Object")


def _kind(s: str) -> str:
    return stats.entries().get(s, {}).get("__type", "")


def _name(i: Item) -> str:
    return templates.item_name(i.template, i.stats)


def _notes(i: Item) -> str:
    inside = f"  (inside {' > '.join(_name(c) for c in i.inside)})" if i.inside else ""
    return inside + ("  ** story item, can't sell **" if i.story else "")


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
            for slot, i in m.worn.items():
                if a.kind == "all" or _kind(i.stats) == a.kind:
                    print(f"    {slot:21} {_name(i)}  ({stats.rarity(i.stats)})  [{i.stats}]")
            print("  carried:")
        else:
            print("  (worn gear unknown: these items are worn or carried)")
        rows: Counter = Counter()  # items that read the same share a line, whatever their templates
        for i, count in m.items.items():
            r = stats.rarity(i.stats)
            if stats.RARITY.get(r, 0) < floor or (a.kind != "all" and _kind(i.stats) != a.kind):
                continue
            rows[-stats.RARITY.get(r, 0), stats.field(i.stats, "Slot") or "-", _name(i), r, i.stats, _notes(i)] += count
        if not rows:
            print(f"    (nothing at {a.min} or above)")
        for (_, slot, name, r, s, notes), count in sorted(rows.items()):
            print(f"    {r:9} {slot:20} {name}{f' x{count}' if count > 1 else ''}  [{s}]{notes}")


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("inv", help="what each party member wears and carries in a save")
    add_save_args(p)
    p.add_argument("--min", default="Uncommon", choices=stats.RARITY, help="lowest rarity shown")
    p.add_argument("--kind", default="all", choices=KINDS)
    p.set_defaults(run=cmd_inv)
