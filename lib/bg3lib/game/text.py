"""Game text (English loca): handle -> string, and search over it."""
from __future__ import annotations

from .. import fsio
from ..formats import loca
from . import paks

PLACEHOLDER = "%%%"  # the game's marker for text that was never written, e.g. "%%% EMPTY"
clean = loca.strip_markup
handle_of = loca.handle_of


def table() -> dict[str, str]:
    return fsio.cached("loca", [paks.path(paks.ENGLISH_PAK)],
                       lambda: loca.parse(paks.package(paks.ENGLISH_PAK).read(paks.ENGLISH_LOCA)))


def get(handle: object, default: str = "") -> str:
    """The text for a handle, "h...;1" stats value or LSF attribute; `default` when there is none."""
    h = handle_of(handle)
    t = clean(table().get(h, default)) if h else default
    return default if t.startswith(PLACEHOLDER) else t


def search(query: str) -> list[tuple[str, str]]:
    q = query.lower()
    return [(h, clean(t)) for h, t in table().items() if q in t.lower()]
