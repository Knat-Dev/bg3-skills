"""Classes, subclasses and what each level grants: the game's progression tables."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import cache

from .. import fsio
from ..formats import lsx
from . import paks, text

# Files in load order; a later file's node with the same UUID replaces an earlier one.
LAYERS = (("Shared.pak", "Public/Shared/"), ("Shared.pak", "Public/SharedDev/"),
          ("Gustav.pak", "Public/Gustav/"), ("Gustav.pak", "Public/GustavDev/"))
PROGRESSIONS = "Progressions/Progressions.lsx"
CLASSES = "ClassDescriptions/ClassDescriptions.lsx"
SPELL_LISTS = "Lists/SpellLists.lsx"
PASSIVE_LISTS = "Lists/PassiveLists.lsx"
KIND = {"0": "class", "1": "subclass", "2": "race"}
_CALL = re.compile(r"(\w+)\(([^)]*)\)")


def layered(rel: str, node_id: str) -> list[lsx.XNode]:
    by_uuid: dict[str, lsx.XNode] = {}
    for pak, prefix in LAYERS:
        p = paks.package(pak)
        try:
            data = p.read(prefix + rel)
        except KeyError:
            continue
        for n in lsx.nodes(data, node_id):
            by_uuid[n.attrs.get("UUID") or id(n)] = n
    return list(by_uuid.values())


@dataclass(frozen=True)
class ClassInfo:
    name: str          # internal, e.g. "Sorcerer", "StormSorcery"
    display: str
    parent: str        # internal name of the base class, "" for a base class
    table: str         # progression table UUID
    hp_first: int
    hp_per_level: int


@dataclass
class Step:
    """What one progression node (class, subclass or race at a level) grants."""
    owner: str
    kind: str
    level: int
    boosts: list[str] = field(default_factory=list)
    passives_added: list[str] = field(default_factory=list)
    passives_removed: list[str] = field(default_factory=list)
    selectors: list[tuple[str, list[str]]] = field(default_factory=list)  # (function, args)
    feat: bool = False  # AllowImprovement: a feat or ability score increase
    subclass_choice: bool = False
    multiclass: bool = False  # the variant of this level used when the class isn't the character's first


@dataclass(frozen=True)
class Data:
    classes: dict[str, ClassInfo]
    steps: list[Step]
    spell_lists: dict[str, tuple[str, list[str]]]    # uuid -> (comment name, spells)
    passive_lists: dict[str, tuple[str, list[str]]]


def _split(v: str | None, seps: str = ";") -> list[str]:
    return [x.strip() for x in re.split(f"[{seps}]", v or "") if x.strip()]


def _build() -> Data:
    raw_classes = layered(CLASSES, "ClassDescription")
    by_uuid = {c.attrs.get("UUID"): c.attrs.get("Name") for c in raw_classes}
    classes = {}
    for c in raw_classes:
        a = c.attrs
        classes[a["Name"]] = ClassInfo(a["Name"], text.get(a.get("DisplayName")) or a["Name"],
                                       by_uuid.get(a.get("ParentGuid"), ""), a.get("ProgressionTableUUID", ""),
                                       int(a.get("BaseHp") or 0), int(a.get("HpPerLevel") or 0))
    steps = []
    for n in layered(PROGRESSIONS, "Progression"):
        a = n.attrs
        steps.append(Step(
            owner=a.get("Name", ""), kind=KIND.get(a.get("ProgressionType", ""), "?"), level=int(a.get("Level") or 0),
            boosts=_split(a.get("Boosts")), passives_added=_split(a.get("PassivesAdded")),
            passives_removed=_split(a.get("PassivesRemoved")),
            selectors=[(f, [x.strip() for x in args.split(",")]) for f, args in _CALL.findall(a.get("Selectors", ""))],
            feat=a.get("AllowImprovement") == "true",
            subclass_choice=any(c.id == "SubClasses" for c in n.children),
            multiclass=a.get("IsMulticlass") == "true"))
    lists = {}
    for rel, kind in ((SPELL_LISTS, "SpellList"), (PASSIVE_LISTS, "PassiveList")):
        lists[kind] = {n.attrs["UUID"]: (n.attrs.get("Name", ""), _split(n.attrs.get("Spells") or n.attrs.get("Passives"), ";,"))
                       for n in layered(rel, kind)}
    return Data(classes, steps, lists["SpellList"], lists["PassiveList"])


@cache
def data() -> Data:
    return fsio.cached("progression", [paks.path(p) for p in ("Shared.pak", "Gustav.pak")], _build)


def find_class(query: str) -> ClassInfo:
    q = query.lower().replace(" ", "")
    for c in data().classes.values():
        if q in (c.name.lower(), c.display.lower().replace(" ", "")):
            return c
    hits = [c for c in data().classes.values() if q in c.name.lower() or q in c.display.lower().replace(" ", "")]
    if len(hits) == 1:
        return hits[0]
    raise SystemExit(f"no single class matches {query!r}" + (f": {', '.join(c.display for c in hits)}" if hits else ""))


def subclasses(base: str) -> list[ClassInfo]:
    return [c for c in data().classes.values() if c.parent == base]


def steps_for(cls: ClassInfo, multiclass: bool = False) -> list[Step]:
    """Steps of a class (or subclass) table, one per level. multiclass=True picks the variant the game uses when
    the class isn't the character's first (only level 1 differs), falling back to the normal step."""
    by_level: dict[int, Step] = {}
    for s in data().steps:
        if s.owner == cls.name and (s.level not in by_level or s.multiclass == multiclass):
            by_level[s.level] = s
    return [by_level[k] for k in sorted(by_level)]
