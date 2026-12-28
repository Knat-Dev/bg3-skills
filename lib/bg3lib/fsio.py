"""All file access goes through here: game files and saves are read-only, writes land only in the cache.

tests/test_readonly.py fails the build if any other module opens a file for writing.
"""
from __future__ import annotations

import os
import pickle
import shutil
import sys
import time
from pathlib import Path
from typing import Callable, TypeVar

from . import config

T = TypeVar("T")

# Bump when a cached builder's output changes shape; every cache rebuilds.
CACHE_VERSION = 12


def read_bytes(path: Path, offset: int = 0, size: int = -1) -> bytes:
    with open(path, "rb") as f:
        f.seek(offset)
        return f.read(size)


def cache_path(rel: str) -> Path:
    """The only place the tool writes. Refuses anything that would land outside the cache."""
    root = config.cache_dir().resolve()
    p = (root / rel).resolve()
    if root not in p.parents:
        raise SystemExit(f"refusing to write outside the cache: {p}")
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def copy_save(src: Path) -> Path:
    """Work on a copy of a save, never the save itself. The original is only opened for reading."""
    dst = cache_path(f"saves/{src.parent.name}.lsv")
    if not (dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime):
        with open(src, "rb") as fi, open(dst, "wb") as fo:
            shutil.copyfileobj(fi, fo)
    return dst


def log(msg: str) -> None:
    print(f"[bg3] {msg}", file=sys.stderr, flush=True)


_loaded: dict[tuple, object] = {}  # what this process already read, so one command loads each cache once


def cached(name: str, deps: list[Path], build: Callable[[], T]) -> T:
    """Pickle `build()` in the cache, keyed on CACHE_VERSION and the mtimes of the files it reads."""
    path = cache_path(f"{name}.pkl")
    key = (CACHE_VERSION, *(int(d.stat().st_mtime) for d in deps))
    if (path, key) in _loaded:
        return _loaded[path, key]
    if path.exists():
        with open(path, "rb") as f:
            k, value = pickle.load(f)
        if k == key:
            _loaded[path, key] = value
            return value
    log(f"building the {name} cache (once per game patch)...")
    t = time.time()
    value = build()
    tmp = path.with_suffix(".tmp")
    with open(tmp, "wb") as f:
        pickle.dump((key, value), f)
    os.replace(tmp, path)  # atomic: a killed build never leaves a half-written cache
    _loaded[path, key] = value
    log(f"{name} cache built in {time.time() - t:.0f}s")
    return value
