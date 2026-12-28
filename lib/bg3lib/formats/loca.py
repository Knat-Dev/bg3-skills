"""LOCA: the game's text table, handle -> string."""
from __future__ import annotations

import re
import struct

HANDLE = re.compile(rb"h[0-9a-g]{8}g[0-9a-g]{4}g[0-9a-g]{4}g[0-9a-g]{4}g[0-9a-g]{12}")
_MARKUP = re.compile(r"<[^>]+>")


def parse(d: bytes) -> dict[str, str]:
    if d[:4] != b"LOCA":
        raise ValueError("not a LOCA file")
    count, text_at = struct.unpack_from("<II", d, 4)
    pos, t, out = 12, text_at, {}
    for _ in range(count):
        key = d[pos:pos + 64].split(b"\0")[0].decode()
        _version, ln = struct.unpack_from("<HI", d, pos + 64)
        pos += 70
        out[key] = d[t:t + ln].split(b"\0")[0].decode("utf-8", "replace")
        t += ln
    return out


def strip_markup(s: str | None) -> str:
    return _MARKUP.sub("", s or "")


def handle_of(v: object) -> str | None:
    """A text handle from a stats value ("h...;1"), an LSF attribute, or raw bytes."""
    if isinstance(v, (bytes, bytearray)):
        m = HANDLE.search(v)
        return m.group(0).decode() if m else None
    if isinstance(v, str) and v.startswith("h"):
        return v.split(";")[0]
    return None
