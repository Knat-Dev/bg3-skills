"""text, stats, item: what the game's own data says."""
from __future__ import annotations

import argparse

from ..game import stats, templates, text
from .common import short

SHOWN_FIELDS = ("Rarity", "Slot", "UseCosts", "Cooldown", "SpellRoll", "SpellSuccess", "SpellFail", "SpellSaveDC",
                "TargetRadius", "AreaRadius", "Damage", "Damage Type", "VersatileDamage", "Weapon Properties",
                "Proficiency Group", "ArmorClass", "Armor Type", "Boosts", "BoostsOnEquipMainHand",
                "PassivesOnEquip", "StatusOnEquip", "Properties", "StatsFunctors", "Requirements")


def cmd_text(a: argparse.Namespace) -> None:
    hits = text.search(a.query)
    for _h, t in hits[: a.limit]:
        print("-", short(t, 400))
    print(f"({len(hits)} matches)")


def cmd_stats(a: argparse.Namespace) -> None:
    ents = stats.entries()
    q = a.name.lower()
    keys = [a.name] if a.name in ents else [k for k in ents if q in k.lower() or q in templates.display_name(k).lower()]
    for k in keys[: a.limit]:
        merged, chain = stats.resolved(k), stats.chain(k)
        print(f"== {k}  ({templates.display_name(k)})  [{merged.get('__file', '')}]  using: {' > '.join(chain[1:]) or '-'}")
        if d := stats.description(k):
            print("   ", d)
        for f in SHOWN_FIELDS:
            if merged.get(f):
                print(f"    {f}: {short(merged[f])}")
    if not keys:
        print("no stats entry matches")


def cmd_item(a: argparse.Namespace) -> None:
    q = a.query.lower()
    hits = [(s, n) for s, n in templates.names().items() if q in n[0].lower()]
    for s, (name, flavour) in hits[: a.limit]:
        print(f"== {name}  [{s}]  rarity={stats.rarity(s)}  slot={stats.field(s, 'Slot') or '-'}")
        for p in filter(None, stats.field(s, "PassivesOnEquip").split(";")):
            print(f"    passive {templates.display_name(p)}: {short(stats.description(p))}")
        if b := stats.field(s, "Boosts"):
            print("    boosts:", short(b))
        if flavour:
            print("    text:", short(flavour))
    print(f"({len(hits)} matches)")


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("text", help="search the game's English text")
    p.add_argument("query")
    p.add_argument("-l", "--limit", type=int, default=20)
    p.set_defaults(run=cmd_text)
    p = sub.add_parser("stats", help="a spell/passive/status/item stats entry, inheritance resolved")
    p.add_argument("name", help="internal name (Target_TAD_BlackHole) or part of a name or display name")
    p.add_argument("-l", "--limit", type=int, default=10)
    p.set_defaults(run=cmd_stats)
    p = sub.add_parser("item", help="items by display name: rarity, slot, passives, flavour text")
    p.add_argument("query")
    p.add_argument("-l", "--limit", type=int, default=10)
    p.set_defaults(run=cmd_item)
