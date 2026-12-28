"""LSPK packages: the game's .pak files and the .lsv save files share this format."""
from __future__ import annotations

import struct
import zlib
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

from compression import zstd

from .. import fsio
from . import lz4

ENTRY_SIZE = 272


@dataclass(frozen=True)
class Entry:
    name: str
    offset: int
    part: int
    flags: int
    size_on_disk: int
    size: int


def unpack(blob: bytes, flags: int, size: int) -> bytes:
    method = flags & 0x0F
    if method == 0:
        return blob
    if method == 1:
        return zlib.decompress(blob)
    if method == 2:
        return lz4.decompress_block(blob)[:size]
    if method == 3:
        return zstd.decompress(blob)
    raise ValueError(f"unknown compression method {method}")


class Package:
    """One LSPK file. Reads only the ranges it needs, never the whole file."""

    def __init__(self, path: Path):
        self.path = path

    @cached_property
    def entries(self) -> list[Entry]:
        head = fsio.read_bytes(self.path, 0, 40)
        if head[:4] != b"LSPK":
            raise ValueError(f"{self.path} is not an LSPK package")
        _version, table, _size = struct.unpack_from("<IQI", head, 4)
        count, packed = struct.unpack("<II", fsio.read_bytes(self.path, table, 8))
        raw = lz4.decompress_block(fsio.read_bytes(self.path, table + 8, packed))
        out = []
        for k in range(count):
            e = raw[k * ENTRY_SIZE:(k + 1) * ENTRY_SIZE]
            name = e[:256].split(b"\0")[0].decode("utf-8", "replace")
            lo, hi, part, flags, on_disk, size = struct.unpack_from("<IHBBII", e, 256)
            out.append(Entry(name, lo | (hi << 32), part, flags, on_disk, size))
        return out

    def find(self, name: str) -> Entry:
        for e in self.entries:
            if e.name == name:
                return e
        raise KeyError(f"{name} is not in {self.path.name}")

    def read(self, entry: Entry | str) -> bytes:
        e = self.find(entry) if isinstance(entry, str) else entry
        path = self.path if e.part == 0 else self.path.with_name(f"{self.path.stem}_{e.part}{self.path.suffix}")
        return unpack(fsio.read_bytes(path, e.offset, e.size_on_disk), e.flags, e.size)
