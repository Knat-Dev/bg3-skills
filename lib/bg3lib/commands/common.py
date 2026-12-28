"""Arguments and output helpers shared by commands."""
from __future__ import annotations

import argparse

from ..save.files import Save, open_save


def add_save_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--save", help="path to a .lsv (default: the newest save)")
    p.add_argument("--char", default=None,
                   help="save-folder prefix of the playthrough's character (default: config `character`)")


def save_from(a: argparse.Namespace) -> Save:
    return open_save(a.save, a.char)


def header(save: Save, what: str) -> None:
    print(f"# {save.name}: {what}")


def short(s: str, n: int = 300) -> str:
    return s if len(s) <= n else s[: n - 1] + "…"
