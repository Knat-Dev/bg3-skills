"""Finding saves and opening them, always through a cache copy."""
from __future__ import annotations

import glob
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

from .. import config, fsio
from ..formats import lsf
from ..formats.lspk import Package

GLOBALS = "Globals.lsf"


def newest(n: int = 1, character: str | None = None) -> list[Path]:
    """Newest .lsv files first. `character` is the save-folder prefix (e.g. "Tav"); default from config."""
    who = config.character() if character is None else character
    pattern = (glob.escape(who) + "-" if who else "") + "*/*.lsv"
    found = [Path(p) for p in glob.glob(str(config.saves_dir() / pattern))]
    if not found:
        raise SystemExit(f"no saves match {pattern!r} in {config.saves_dir()}")
    return sorted(found, key=lambda p: p.stat().st_mtime, reverse=True)[:n]


@dataclass
class Save:
    original: Path

    @property
    def name(self) -> str:
        return self.original.parent.name

    @cached_property
    def nodes(self) -> list[lsf.Node]:
        """The save's world state (Globals.lsf), parsed from the cache copy."""
        return lsf.parse(Package(fsio.copy_save(self.original)).read(GLOBALS))

    @cached_property
    def children(self) -> dict[int, list[int]]:
        return lsf.children(self.nodes)


def open_save(path: str | None = None, character: str | None = None) -> Save:
    return Save(Path(path) if path else newest(1, character)[0])
