"""LSX: the XML form of Larian's tree format (progressions, classes, feats, lists, quests)."""
from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass, field


@dataclass
class XNode:
    id: str
    attrs: dict[str, str]          # attribute id -> value (or text handle, for translated strings)
    children: list["XNode"] = field(default_factory=list)

    def walk(self):
        yield self
        for c in self.children:
            yield from c.walk()


def _node(e: ET.Element) -> XNode:
    attrs = {a.get("id"): (a.get("handle") or a.get("value") or "") for a in e.findall("attribute")}
    kids = [_node(c) for ch in e.findall("children") for c in ch.findall("node")]
    return XNode(e.get("id"), attrs, kids)


def parse(d: bytes) -> list[XNode]:
    """Every top-level node of every region."""
    root = ET.fromstring(d)
    return [_node(n) for region in root.iter("region") for top in region.findall("node")
            for ch in top.findall("children") for n in ch.findall("node")]


def nodes(d: bytes, node_id: str) -> list[XNode]:
    return [n for top in parse(d) for n in top.walk() if n.id == node_id]
