"""trader: what a trader can stock, from the game files."""
from __future__ import annotations

import argparse

from ..game import stats, templates, traders
from ..game.stats import RARITY

ORDER = list(RARITY)


def cmd_trader(a: argparse.Namespace) -> None:
    hits = traders.find(a.name)
    if not hits:
        raise SystemExit(f"no trader named like {a.name!r}")
    floor = ORDER.index(a.min) if a.min in ORDER else 0
    for t in hits:
        print(f"== {t.name}  (level {t.level}; tables {', '.join(t.tables)})")
        print("   possible stock, rolled from these tables; what's on the shelf now is a subset")
        rows = []
        for item in (i for table in t.tables for i in traders.pool(table)):
            if item not in stats.entries():
                continue
            r = stats.rarity(item)
            if r in ORDER and ORDER.index(r) >= floor:
                rows.append((ORDER.index(r), r, templates.display_name(item), item))
        for _o, r, name, item in sorted(set(rows), reverse=True):
            print(f"  {r:<9} {name}  [{item}]")


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("trader", help="what a trader can stock (game files), by rarity")
    p.add_argument("name", help="part of the trader's name")
    p.add_argument("--min", default="Rare", help=f"lowest rarity shown: {', '.join(ORDER)} (default Rare)")
    p.set_defaults(run=cmd_trader)
