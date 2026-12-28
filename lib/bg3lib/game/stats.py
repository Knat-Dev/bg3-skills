"""Stats entries (spells, passives, statuses, items) with `using` inheritance."""
from __future__ import annotations

import re
from functools import cache

from .. import fsio
from . import paks, text

_ENTRY = re.compile(r"\n(?=new entry )")
_NAME = re.compile(r'new entry "([^"]+)"')
_FIELD = re.compile(r'data "([^"]+)" "([^"]*)"')
_USING = re.compile(r'using "([^"]+)"')
_TYPE = re.compile(r'type "(\w+)"')
_PARAM = re.compile(r"\[(\d+)\]")
MAX_DEPTH = 12  # inheritance chains in the game are far shorter; this only stops cycles

RARITY = {"Common": 0, "Uncommon": 1, "Rare": 2, "VeryRare": 3, "Legendary": 4}


def _build() -> dict[str, dict[str, str]]:
    entries: dict[str, dict[str, str]] = {}
    for pak in paks.CONTENT_PAKS:
        p = paks.package(pak)
        for e in p.entries:
            if "Stats/Generated/Data/" not in e.name or not e.name.endswith(".txt") or not paks.balanced(e):
                continue
            kind = e.name.rsplit("/", 1)[-1][:-4]
            for block in _ENTRY.split(p.read(e).decode("utf-8", "replace")):
                m = _NAME.match(block)
                if not m:
                    continue
                ent = entries.setdefault(m.group(1), {})
                ent.update(_FIELD.findall(block))
                if u := _USING.search(block):
                    ent["__using"] = u.group(1)
                if t := _TYPE.search(block):
                    ent["__type"] = t.group(1)
                ent["__file"] = kind
    return entries


@cache
def entries() -> dict[str, dict[str, str]]:
    return fsio.cached("stats", [paks.path(p) for p in paks.CONTENT_PAKS], _build)


def chain(name: str) -> list[str]:
    out, cur = [], name
    while cur in entries() and len(out) < MAX_DEPTH:
        out.append(cur)
        cur = entries()[cur].get("__using")
    return out


def resolved(name: str) -> dict[str, str]:
    merged: dict[str, str] = {}
    for c in reversed(chain(name)):
        merged.update(entries()[c])
    return merged


def field(name: str, key: str) -> str:
    for c in chain(name):
        if key in entries()[c]:
            return entries()[c][key]
    return ""


def rarity(name: str) -> str:
    return field(name, "Rarity") or "Common"


def fill_params(desc: str, params: str) -> str:
    ps = params.split(";") if params else []
    return _PARAM.sub(lambda m: ps[int(m.group(1)) - 1] if int(m.group(1)) <= len(ps) else m.group(0), desc)


def description(name: str) -> str:
    h = text.handle_of(field(name, "Description"))
    return fill_params(text.get(h), field(name, "DescriptionParams")) if h else ""
