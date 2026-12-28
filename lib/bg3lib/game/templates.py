"""Root templates: the display name and flavour text of items.

Several templates can share one stats entry (a plain chain shirt and a named one), so an item in a save should be
named by its template; the by-stats name is the first template's and only fits lookups that start from stats.
"""
from __future__ import annotations

from functools import cache

from .. import fsio
from ..formats import lsf
from . import paks, stats, text

MAX_PARENTS = 8


def _build() -> tuple[dict[str, tuple[str, str]], dict[str, str]]:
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
    by_template: dict[str, str] = {}
    for key, (_dn, _parent, stat, _desc) in tmpl.items():
        cur = key
        for _ in range(MAX_PARENTS):  # a template without its own name inherits its parent's
            if cur not in tmpl:
                break
            h = tmpl[cur][0]
            if h and h in loca:
                name = text.clean(loca[h])
                if name and not name.startswith(text.PLACEHOLDER):
                    by_template[key] = name
                if stat and stat not in names:
                    d = tmpl[key][3] or tmpl[cur][3]
                    names[stat] = (name, text.get(d) if d else "")
                break
            cur = tmpl[cur][1]
    return names, by_template


@cache
def _tables() -> tuple[dict[str, tuple[str, str]], dict[str, str]]:
    return fsio.cached("names", [paks.path(p) for p in paks.CONTENT_PAKS], _build)


def names() -> dict[str, tuple[str, str]]:
    """stats name -> (display name, flavour text)"""
    return _tables()[0]


def item_name(template: str, stat: str) -> str:
    """The name of one particular item: its template's, else the one its stats entry goes by."""
    return _tables()[1].get(template) or display_name(stat)


def display_name(stat: str) -> str:
    h = text.handle_of(stats.field(stat, "DisplayName"))
    if h and (t := text.get(h)):
        return t
    return names().get(stat, (stat, ""))[0]
