"""dialog: the dialogue holding a line, its tree, rolls, approval and flags."""
from __future__ import annotations

import argparse

from ..game import dialogs
from .common import short


def _line(n: dialogs.DNode, depth: int, flags: bool) -> str:
    s = f"{'  ' * depth}[{n.kind}] {short(n.text, 140)!r}"
    if n.roll:
        s += "  ROLL " + "/".join(str(n.roll[k]) for k in ("RollType", "Skill", "Ability") if k in n.roll)
    if n.approval:
        s += f"  APPROVAL: {n.approval}"
    if flags and n.checks:
        s += "  NEEDS[" + ", ".join(f"{t}:{u[:8]}={v}" for t, u, v in n.checks) + "]"
    if flags and n.sets:
        s += "  SETS[" + ", ".join(f"{t}:{u[:8]}={v}" for t, u, v in n.sets) + "]"
    return s


def cmd_dialog(a: argparse.Namespace) -> None:
    handles, files = dialogs.files_with_line(a.line)
    if not handles:
        raise SystemExit("no game text matches that line")
    if not files:
        raise SystemExit(f"{len(handles)} text matches, but none is in a dialogue file")
    for path in files[: a.files]:
        d = dialogs.load(path)
        print(f"=== {path}")
        seen: set[str] = set()

        def walk(u: str, depth: int) -> None:
            n = d.nodes.get(u)
            if n is None:
                return
            if u in seen:
                print("  " * depth + "-> (already shown above)")
                return
            seen.add(u)
            print(_line(n, depth, a.flags))
            if depth < a.depth:
                for c in n.children:
                    walk(c, depth + 1)

        for n in d.holding(handles):
            walk(n.uuid, 0)
        if a.options:
            print("--- every player line in this file:")
            for n in d.player_lines():
                print(_line(n, 1, a.flags))


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("dialog", help="find the dialogue holding LINE and print its tree")
    p.add_argument("line", help="on-screen text, or part of it")
    p.add_argument("-d", "--depth", type=int, default=5)
    p.add_argument("--files", type=int, default=3, help="most dialogue files to show")
    p.add_argument("--flags", action="store_true", help="also show the flags each node needs and sets")
    p.add_argument("--options", action="store_true", help="also list every player line in the file")
    p.set_defaults(run=cmd_dialog)
