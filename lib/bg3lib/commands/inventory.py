"""inv: what each party member carries."""
from __future__ import annotations

import argparse

from ..game import stats, templates
from ..save import party
from .common import add_save_args, header, save_from

KINDS = ("all", "Armor", "Weapon", "Object")


def cmd_inv(a: argparse.Namespace) -> None:
    save = save_from(a)
    floor = stats.RARITY[a.min]
    header(save, f"what each party member carries (bag and worn, not told apart; camp chest not included), "
                 f"rarity >= {a.min}")
    for m in party.inventories(save):
        rows = []
        for s, count in m.items.items():
            r = stats.rarity(s)
            kind = stats.entries().get(s, {}).get("__type", "")
            if stats.RARITY.get(r, 0) < floor or (a.kind != "all" and kind != a.kind):
                continue
            rows.append((-stats.RARITY.get(r, 0), stats.field(s, "Slot") or "-", templates.display_name(s), r, s, count))
        print(f"\n## {m.name}")
        for _, slot, name, r, s, count in sorted(rows):
            print(f"  {r:9} {slot:20} {name}{f' x{count}' if count > 1 else ''}  [{s}]")


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("inv", help="what each party member carries in a save")
    add_save_args(p)
    p.add_argument("--min", default="Uncommon", choices=stats.RARITY, help="lowest rarity shown")
    p.add_argument("--kind", default="all", choices=KINDS)
    p.set_defaults(run=cmd_inv)
