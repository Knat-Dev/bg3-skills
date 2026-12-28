"""Traders and what they can stock: level character templates with TradeTreasures, expanded through the game's
treasure tables. This is the pool a trader's stock is rolled from, not the stock itself: a save keeps the rolled
stock only with the level's own objects, which this package doesn't read yet.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from functools import cache

from .. import fsio
from ..formats import lsf
from . import paks, text

LEVEL_CHARACTERS = re.compile(r"Levels/([^/]+)/Characters/_merged\.lsf$")
TABLE_FILE = "TreasureTable.txt"
_TABLE = re.compile(r'\nnew treasuretable "([^"]+)"')
_OBJECT = re.compile(r'object category "([TI])_([^"]+)"')
MAX_DEPTH = 8


@dataclass(frozen=True)
class Trader:
    name: str
    level: str
    tables: tuple[str, ...]


def _traders() -> list[Trader]:
    out = []
    for pak in paks.CONTENT_PAKS:
        p = paks.package(pak)
        for e in p.entries:
            m = LEVEL_CHARACTERS.search(e.name)
            if not m or not paks.balanced(e):
                continue
            nodes = lsf.parse(p.read(e))
            kids: dict[int, list[int]] = {}
            for i, n in enumerate(nodes):
                kids.setdefault(n.parent, []).append(i)
            for i, n in enumerate(nodes):
                if n.name != "GameObjects":
                    continue
                trade = [k for k in kids.get(i, []) if nodes[k].name == "TradeTreasures"]
                tables = tuple(nodes[t].attrs.get("Object") for k in trade for t in kids.get(k, [])
                               if nodes[t].attrs.get("Object"))
                if tables:
                    out.append(Trader(text.get(n.attrs.get("DisplayName")) or n.attrs.get("Name", "?"), m.group(1), tables))
    return out


def _tables() -> dict[str, str]:
    out = {}
    for pak in paks.CONTENT_PAKS:
        p = paks.package(pak)
        for e in p.entries:
            if e.name.endswith(TABLE_FILE) and paks.balanced(e):
                body = "\n" + p.read(e).decode("utf-8", "replace")
                starts = list(_TABLE.finditer(body))
                for a, b in zip(starts, starts[1:] + [None]):
                    out[a.group(1)] = body[a.end(): b.start() if b else len(body)]
    return out


@cache
def traders() -> list[Trader]:
    return fsio.cached("traders", paks.content_paths(), _traders)


@cache
def tables() -> dict[str, str]:
    return fsio.cached("treasure", paks.content_paths(), _tables)


def pool(table: str) -> list[str]:
    """Every item stats name a treasure table can produce, sub-tables expanded, first appearance order."""
    seen: dict[str, None] = {}

    def walk(name: str, depth: int) -> None:
        if depth > MAX_DEPTH:
            return
        for kind, ref in _OBJECT.findall(tables().get(name, "")):
            if kind == "T":
                walk(ref, depth + 1)
            else:
                seen.setdefault(ref, None)
    walk(table, 0)
    return list(seen)


def find(query: str) -> list[Trader]:
    q = query.lower()
    return [t for t in traders() if q in t.name.lower()]
