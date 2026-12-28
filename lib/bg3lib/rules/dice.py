"""Exact probabilities for BG3 attack rolls and saving throws.

Rules modelled (5e as BG3 applies them): a natural 20 always hits and crits; a natural 1 always misses;
a crit doubles the damage dice, not the flat bonus; advantage takes the best of two d20s, disadvantage the
worst; bonus dice (Bless, Guidance, Sweet Stone Features) add to the roll [bg3.wiki: Attacks, Critical hit].
Saves: success at or above the DC; ordinary saves have no automatic result on a natural 20 or 1
[bg3.wiki: Saving throws]. Concentration and dialogue saves are exceptions there and are not modelled.
Feat trade-offs (Great Weapon Master, Sharpshooter) are not assumed: pass their numbers in explicitly.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from fractions import Fraction
from itertools import product

_TERM = re.compile(r"([+-]?)\s*(?:(\d*)d(\d+)|(\d+))")


@dataclass(frozen=True)
class Damage:
    dice: tuple[tuple[int, int], ...]  # (count, sides), count negative for subtracted dice
    flat: int

    @classmethod
    def parse(cls, expr: str) -> "Damage":
        dice, flat, pos = [], 0, 0
        expr = expr.replace(" ", "")
        for m in _TERM.finditer(expr):
            if m.start() != pos:
                raise ValueError(f"can't read {expr!r} at {expr[pos:]!r}")
            sign = -1 if m.group(1) == "-" else 1
            if m.group(3):
                dice.append((sign * int(m.group(2) or 1), int(m.group(3))))
            else:
                flat += sign * int(m.group(4))
            pos = m.end()
        if pos != len(expr) or not expr:
            raise ValueError(f"can't read damage {expr!r}; use e.g. 2d6+5")
        return cls(tuple(dice), flat)

    def mean(self, crit: bool = False) -> Fraction:
        per_die = sum(Fraction(c * (s + 1), 2) for c, s in self.dice)
        return per_die * (2 if crit else 1) + self.flat


def _d20(advantage: int) -> dict[int, Fraction]:
    """Distribution of the kept d20: advantage 1, disadvantage -1, straight 0."""
    dist = {v: Fraction(0) for v in range(1, 21)}
    rolls = [(r,) for r in range(1, 21)] if advantage == 0 else list(product(range(1, 21), repeat=2))
    for r in rolls:
        dist[max(r) if advantage > 0 else min(r)] += Fraction(1, len(rolls))
    return dist


def _bonus_dist(dice: list[tuple[int, int]]) -> dict[int, Fraction]:
    dist = {0: Fraction(1)}
    for count, sides in dice:
        for _ in range(abs(count)):
            nxt: dict[int, Fraction] = {}
            for total, p in dist.items():
                for face in range(1, sides + 1):
                    k = total + (face if count > 0 else -face)
                    nxt[k] = nxt.get(k, Fraction(0)) + p / sides
            dist = nxt
    return dist


@dataclass(frozen=True)
class Attack:
    hit: Fraction        # any hit, crits included
    crit: Fraction
    mean_damage: Fraction


def attack(to_hit: int, ac: int, damage: Damage, advantage: int = 0, crit_on: int = 20,
           roll_bonus: list[tuple[int, int]] | None = None) -> Attack:
    hit = crit = Fraction(0)
    bonus = _bonus_dist(roll_bonus or [])
    for face, pf in _d20(advantage).items():
        if face >= crit_on:
            crit += pf
            hit += pf
        elif face != 1:
            hit += pf * sum(pb for b, pb in bonus.items() if face + to_hit + b >= ac)
    normal = hit - crit
    return Attack(hit, crit, normal * damage.mean() + crit * damage.mean(crit=True))


def save_fails(dc: int, save_bonus: int, advantage: int = 0, roll_bonus: list[tuple[int, int]] | None = None) -> Fraction:
    bonus = _bonus_dist(roll_bonus or [])
    return sum((pf * pb for face, pf in _d20(advantage).items() for b, pb in bonus.items()
                if face + save_bonus + b < dc), Fraction(0))
