"""LSMF: the entity-component snapshot a BG3 save keeps in Globals.lsf (node "NewAge", attribute "NewAge").

Worked out from saves (patch 8); no public spec. Every offset stored in the blob is relative to byte 48, so the
absolute position is value + BASE.

    0   "LSMF" 01 01 00 08
    16  u64  schema offset
    56  u64  x4: (entity data start, entity data end, component index start, component index end)

Schema (at the schema offset): two hashes, two u64s, a NUL, then every type name packed back to back with no
separator, then one 48-byte record per type:
    u64 name offset (from the NUL), u64 name length, u64 hash, u32 row size, u32 type version, u64 row count,
    u64 rows offset.
Type 1 is core.v0.EntityId: a pool of 16-byte entity ids. Its first N rows are the entities themselves, in entity
index order; the rows after them are ids that other rows point at.

Component index: 32-byte records (u64 start, u64 end, u64 type, u64 count), start = all ones for none. Each
lists, as u32 entity indices, the entities that have that component, in the order of the type's rows.

Inside rows, a reference to an entity is a u64 offset of a pool row; strings and arrays are (u64 start, u64 end
or length) pairs.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass
from functools import cached_property

MAGIC = b"LSMF"
BASE = 48
NONE = 0xFFFFFFFFFFFFFFFF
ENTITY_ID = "core.v0.EntityId"
_RECORD = struct.Struct("<QQQIIQQ")
_INDEX = struct.Struct("<QQQQ")


@dataclass(frozen=True)
class Type:
    name: str
    size: int
    version: int
    count: int
    rows: int  # absolute offset of the first row


def _u64(d: bytes, pos: int) -> int:
    return struct.unpack_from("<Q", d, pos)[0]


class Blob:
    def __init__(self, data: bytes):
        if data[:4] != MAGIC:
            raise ValueError("not an LSMF blob")
        self.data = data

    @cached_property
    def types(self) -> list[Type]:
        d = self.data
        names = _u64(d, 16) + BASE              # the NUL before the first name
        end = names + 1
        while end < len(d) and 32 <= d[end] < 127:
            end += 1
        pos = end + (-(end - names)) % 8        # records are 8-aligned from the NUL
        out = []
        while pos + _RECORD.size <= len(d):
            off, ln, _hash, size, version, count, rows = _RECORD.unpack_from(d, pos)
            if not (0 < ln < 256 and off + ln <= end - names):
                break
            out.append(Type(d[names + off:names + off + ln].decode("ascii"), size, version, count, rows + BASE))
            pos += _RECORD.size
        if not out or out[min(1, len(out) - 1)].name != ENTITY_ID:
            raise ValueError("LSMF schema not recognised")
        return out

    @cached_property
    def _by_name(self) -> dict[str, int]:
        return {t.name: i for i, t in enumerate(self.types)}

    @cached_property
    def _owners(self) -> dict[int, tuple[int, ...]]:
        d = self.data
        start, end = _u64(d, 72) + BASE, _u64(d, 80) + BASE
        out = {}
        for pos in range(start, end, _INDEX.size):
            s, _e, t, n = _INDEX.unpack_from(d, pos)
            if s != NONE:
                out[t] = struct.unpack_from(f"<{n}I", d, s + BASE)
        return out

    def rows(self, name: str) -> list[bytes]:
        t = self.types[self._by_name[name]]
        return [self.data[t.rows + k * t.size:t.rows + (k + 1) * t.size] for k in range(t.count)]

    def entities_with(self, name: str) -> tuple[int, ...]:
        return self._owners.get(self._by_name[name], ())

    def component(self, name: str) -> dict[int, bytes]:
        """entity index -> its row of the component"""
        return dict(zip(self.entities_with(name), self.rows(name)))

    @cached_property
    def _entity_of_id(self) -> dict[bytes, int]:
        n = 1 + max((max(v) for v in self._owners.values() if v), default=-1)
        pool = self.types[self._by_name[ENTITY_ID]]
        d = self.data
        return {d[pool.rows + 16 * i:pool.rows + 16 * (i + 1)]: i for i in range(n)}

    def entity_at(self, ref: int) -> int | None:
        """The entity a stored reference (offset of a pool row) names."""
        if ref == NONE:
            return None
        p = ref + BASE
        return self._entity_of_id.get(self.data[p:p + 16])

    def string(self, start: int, length: int) -> str:
        return self.data[start + BASE:start + BASE + length].decode("utf-8", "replace")

    def u64s(self, start: int, end: int) -> list[int]:
        return [_u64(self.data, p) for p in range(start + BASE, end + BASE, 8)]

    def u64(self, ref: int, at: int = 0) -> int:
        return _u64(self.data, ref + BASE + at)
