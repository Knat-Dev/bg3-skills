"""saves: the newest saves."""
from __future__ import annotations

import argparse
import time

from ..save import files


def cmd_saves(a: argparse.Namespace) -> None:
    for s in files.newest(a.n, a.char):
        print(time.strftime("%m-%d %H:%M", time.localtime(s.stat().st_mtime)), s.parent.name)


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("saves", help="list the newest saves")
    p.add_argument("-n", type=int, default=10)
    p.add_argument("--char", default=None, help="save-folder prefix (default: config `character`)")
    p.set_defaults(run=cmd_saves)
