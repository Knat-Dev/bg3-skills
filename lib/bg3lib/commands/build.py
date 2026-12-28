"""class, feat, math: the rules a build is planned from."""
from __future__ import annotations

import argparse
import re

from ..game import feats, progression, stats, templates
from ..rules import dice
from .common import short

_BOOKKEEPING = ("UnlockedSpellSlotLevel",)  # passives that only mark slot levels as unlocked
_RESOURCE = re.compile(r"ActionResource\((\w+),(\d+),(\d+)\)")


def _names(ids: list[str]) -> str:
    return ", ".join(templates.display_name(i) for i in ids)


def _resource(b: str) -> str:
    m = _RESOURCE.fullmatch(b)
    if not m:
        return b
    res, amount, level = m.groups()
    return f"{res} +{amount}" + (f" (level {level})" if res == "SpellSlot" else "")


def _selector(fn: str, args: list[str], d: progression.Data) -> str:
    lists = {**d.spell_lists, **d.passive_lists}
    _label, members = lists.get(args[0], ("", [])) if args else ("", [])
    count = args[1] if len(args) > 1 else "?"
    match fn:
        case "SelectSpells":
            return f"choose {count} spell(s) from: {_names(members)}"
        case "AddSpells":
            return f"gain spells: {_names(members)}"
        case "SelectPassives":
            return f"choose {count}: {_names(members)}"
        case "ReplacePassives":
            return f"may swap {count}: {_names(members)}"
        case "SelectSkills" | "SelectSkillsExpertise":
            return f"{'expertise in' if 'Expertise' in fn else 'proficiency in'} {count} skill(s)"
        case "SelectAbilityBonus":
            return "ability score bonuses (race)"
        case _:
            return f"{fn}({', '.join(args)})"


def _print_steps(title: str, steps: list[progression.Step], levels: range, d: progression.Data) -> None:
    print(f"\n## {title}")
    for s in steps:
        if s.level not in levels:
            continue
        parts = []
        shown = [p for p in s.passives_added if not p.startswith(_BOOKKEEPING)]
        if shown:
            parts.append("features: " + "; ".join(f"{templates.display_name(p)} [{p}]" for p in shown))
        if s.passives_removed:
            parts.append("removes: " + _names(s.passives_removed))
        if s.boosts:
            parts.append("boosts: " + ", ".join(_resource(b) for b in s.boosts))
        parts += [_selector(f, a, d) for f, a in s.selectors]
        if s.feat:
            parts.append("FEAT or ability score increase")
        if s.subclass_choice:
            parts.append("choose a subclass")
        print(f"  L{s.level}: " + ("\n       ".join(parts) or "-"))


def cmd_class(a: argparse.Namespace) -> None:
    d = progression.data()
    if not a.name:
        for c in sorted((c for c in d.classes.values() if not c.parent), key=lambda c: c.display):
            subs = ", ".join(s.display for s in progression.subclasses(c.name))
            print(f"{c.display} [{c.name}]  hp {c.hp_first}+{c.hp_per_level}/level  subclasses: {subs}")
        return
    cls = progression.find_class(a.name)
    base = progression.find_class(cls.parent) if cls.parent else cls
    lo, _, hi = a.levels.partition("-")
    levels = range(int(lo), int(hi or lo) + 1)
    print(f"# {base.display}" + (f" / {cls.display}" if cls is not base else "") +
          f": hp {base.hp_first} at level 1, +{base.hp_per_level} per level. Levels {levels.start}-{levels.stop - 1}"
          + (" (as a multiclass)" if a.multiclass else ""))
    _print_steps(base.display, progression.steps_for(base, a.multiclass), levels, d)
    if cls is not base:
        _print_steps(cls.display, progression.steps_for(cls), levels, d)
    elif subs := progression.subclasses(base.name):
        print(f"\nsubclasses: {', '.join(f'{s.display} [{s.name}]' for s in subs)}")


def cmd_feat(a: argparse.Namespace) -> None:
    q = (a.query or "").lower()
    hits = [f for f in feats.feats() if q in f.display.lower() or q in f.name.lower()]
    for f in hits:
        if not q:
            print(f"- {f.display} [{f.name}]")
            continue
        print(f"== {f.display} [{f.name}]" + ("  (repeatable)" if f.repeatable else ""))
        if f.requirements:
            print("    requires:", f.requirements.replace("&apos;", "'"))
        print("   ", short(f.description, 600))
        for p in f.passives:
            print(f"    passive {templates.display_name(p)} [{p}]: {short(stats.description(p))}")
        if f.selectors:
            print("    choices:", f.selectors)
    print(f"({len(hits)} feats)")


def _pct(x) -> str:
    return f"{float(x) * 100:.1f}%"


def cmd_math(a: argparse.Namespace) -> None:
    adv = 1 if a.adv else -1 if a.dis else 0
    bonus = list(dice.Damage.parse(a.roll_bonus).dice) if a.roll_bonus else []
    if a.save_dc is not None:
        fail = dice.save_fails(a.save_dc, a.save_bonus, adv, bonus)
        print(f"save DC {a.save_dc} vs +{a.save_bonus}: fails {_pct(fail)}, succeeds {_pct(1 - fail)}")
        if a.damage:
            dmg = dice.Damage.parse(a.damage).mean()
            mean = fail * dmg + (1 - fail) * (dmg / 2 if a.half else 0)
            print(f"damage {a.damage}: mean {float(dmg):.1f} on a fail; expected {float(mean):.2f} per target"
                  + (" (half on a save)" if a.half else ""))
        return
    if a.to_hit is None or a.ac is None or not a.damage:
        raise SystemExit("attack math needs --to-hit, --ac and --damage (or --save-dc for a save)")
    r = dice.attack(a.to_hit, a.ac, dice.Damage.parse(a.damage), adv, a.crit_on, bonus)
    print(f"+{a.to_hit} vs AC {a.ac}{' with ' + a.roll_bonus if a.roll_bonus else ''}"
          f"{' advantage' if adv > 0 else ' disadvantage' if adv < 0 else ''}: "
          f"hit {_pct(r.hit)} (crit {_pct(r.crit)}); damage {a.damage}: expected {float(r.mean_damage):.2f} per attack")


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("class", help="classes and subclasses, and what each level grants")
    p.add_argument("name", nargs="?", help="class or subclass (internal or display name); omit to list all")
    p.add_argument("--levels", default="1-12", help="e.g. 5 or 3-6")
    p.add_argument("--multiclass", action="store_true", help="level 1 as a second class (fewer proficiencies)")
    p.set_defaults(run=cmd_class)
    p = sub.add_parser("feat", help="feats: requirements, effects, text")
    p.add_argument("query", nargs="?", help="part of a feat name; omit to list all")
    p.set_defaults(run=cmd_feat)
    p = sub.add_parser("math", help="exact hit, crit, save and expected-damage odds")
    p.add_argument("--to-hit", type=int, help="attack bonus, e.g. 11")
    p.add_argument("--ac", type=int)
    p.add_argument("--damage", help="damage expression, e.g. 2d6+16+1d4")
    p.add_argument("--roll-bonus", help="dice added to the d20, e.g. 1d4 for Bless")
    adv = p.add_mutually_exclusive_group()
    adv.add_argument("--adv", action="store_true")
    adv.add_argument("--dis", action="store_true")
    p.add_argument("--crit-on", type=int, default=20, help="lowest natural roll that crits (19 with Improved Critical)")
    p.add_argument("--save-dc", type=int, help="model a saving throw instead of an attack")
    p.add_argument("--save-bonus", type=int, default=0)
    p.add_argument("--half", action="store_true", help="the spell deals half damage on a successful save")
    p.set_defaults(run=cmd_math)
