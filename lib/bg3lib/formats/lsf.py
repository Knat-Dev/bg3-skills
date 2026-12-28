"""LSF: Larian's binary tree format (root templates, save globals). Parsed into a flat node list."""
from __future__ import annotations

import struct
import uuid
from dataclasses import dataclass, field

from . import lz4

# Attribute type ids (subset this tool decodes; others stay raw bytes).
_STRING_TYPES = {20, 21, 22, 23, 29, 30}
_UUID, _INT32, _UINT32, _BOOL = 31, 4, 5, 19


@dataclass
class Node:
    name: str
    parent: int  # index into the node list, -1 for a root
    attrs: dict[str, object] = field(default_factory=dict)


def _section(d: bytes, pos: int, size: int, packed: int) -> tuple[bytes, int]:
    if packed == 0:
        return d[pos:pos + size], pos + size
    raw = lz4.decompress(d[pos:pos + packed])
    if len(raw) != size:
        raise ValueError(f"LSF section decoded to {len(raw)} bytes, expected {size}")
    return raw, pos + packed


def _names(s: bytes) -> list[list[str]]:
    (buckets,) = struct.unpack_from("<I", s, 0)
    p, out = 4, []
    for _ in range(buckets):
        (count,) = struct.unpack_from("<H", s, p)
        p += 2
        chain = []
        for _ in range(count):
            (ln,) = struct.unpack_from("<H", s, p)
            p += 2
            chain.append(s[p:p + ln].decode("utf-8", "replace"))
            p += ln
        out.append(chain)
    return out


def _guid(raw: bytes) -> str:
    """Larian writes the last 8 GUID bytes with each byte pair swapped; undo it so ids match the game's text files."""
    tail = bytes(b for i in range(8, 16, 2) for b in (raw[i + 1], raw[i]))
    return str(uuid.UUID(bytes_le=raw[:8] + tail))


def _value(t: int, raw: bytes) -> object:
    if t in _STRING_TYPES:
        return raw.split(b"\0")[0].decode("utf-8", "replace")
    if t == _UUID and len(raw) == 16:
        return _guid(raw)
    if t in (_INT32, _UINT32) and len(raw) == 4:
        return struct.unpack("<i" if t == _INT32 else "<I", raw)[0]
    if t == _BOOL and raw:
        return bool(raw[0])
    return raw


def parse(d: bytes) -> list[Node]:
    if d[:4] != b"LSOF":
        raise ValueError("not an LSF file")
    su, sp, _ku, _kp, nu, np_, au, ap, vu, vp = struct.unpack_from("<10I", d, 16)
    pos = 64
    strings, pos = _section(d, pos, su, sp)
    nodes_raw, pos = _section(d, pos, nu, np_)
    attrs_raw, pos = _section(d, pos, au, ap)
    values, pos = _section(d, pos, vu, vp)
    names = _names(strings)

    def name(h: int) -> str:
        return names[h >> 16][h & 0xFFFF]

    nodes = []
    for k in range(len(nodes_raw) // 12):
        h, _first_attr, parent = struct.unpack_from("<Iii", nodes_raw, k * 12)
        nodes.append(Node(name(h), parent))
    off = 0
    for k in range(len(attrs_raw) // 12):
        h, type_len, owner = struct.unpack_from("<IIi", attrs_raw, k * 12)
        t, ln = type_len & 0x3F, type_len >> 6
        raw = values[off:off + ln]
        off += ln
        if 0 <= owner < len(nodes):
            nodes[owner].attrs[name(h)] = _value(t, raw)
    return nodes


def children(nodes: list[Node]) -> dict[int, list[int]]:
    kids: dict[int, list[int]] = {}
    for i, n in enumerate(nodes):
        kids.setdefault(n.parent, []).append(i)
    return kids
