"""Root templates: the display name and flavour text of each item stats entry."""
from __future__ import annotations

from functools import cache

from .. import fsio
from ..formats import lsf
from . import paks, stats, text

MAX_PARENTS = 8


def _build() -> dict[str, tuple[str, str]]:
    loca = text.table()
    tmpl: dict[str, tuple[str | None, str | None, str | None, str | None]] = {}
    for pak in paks.CONTENT_PAKS:
        p = paks.package(pak)
        for e in p.entries:
            if not e.name.endswith("RootTemplates/_merged.lsf") or not paks.balanced(e):
                continue
            for n in lsf.parse(p.read(e)):
                a = n.attrs
                if n.name == "GameObjects" and a.get("MapKey"):
                    tmpl[a["MapKey"]] = (text.handle_of(a.get("DisplayName")), a.get("ParentTemplateId"),
                                         a.get("Stats"), text.handle_of(a.get("Description")))
    names: dict[str, tuple[str, str]] = {}
    for key, (_dn, _parent, stat, _desc) in tmpl.items():
        if not stat or stat in names:
            continue
        cur = key
        for _ in range(MAX_PARENTS):  # a template without its own name inherits its parent's
            if cur not in tmpl:
                break
            h = tmpl[cur][0]
            if h and h in loca:
                d = tmpl[key][3] or tmpl[cur][3]
                names[stat] = (text.clean(loca[h]), text.get(d) if d else "")
                break
            cur = tmpl[cur][1]
    return names


@cache
def names() -> dict[str, tuple[str, str]]:
    """stats name -> (display name, flavour text)"""
    return fsio.cached("names", [paks.path(p) for p in paks.CONTENT_PAKS], _build)


def display_name(stat: str) -> str:
    h = text.handle_of(stats.field(stat, "DisplayName"))
    if h and (t := text.get(h)):
        return t
    return names().get(stat, (stat, ""))[0]
