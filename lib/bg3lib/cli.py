"""bg3: read-only facts from Baldur's Gate 3's game files and saves."""
from __future__ import annotations

import argparse

from .commands import build, dialog, inventory, lookup, party, profile, saves, story, trader

COMMANDS = (profile, lookup, dialog, build, party, inventory, trader, story, saves)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="bg3", description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    for module in COMMANDS:
        module.register(sub)
    a = ap.parse_args(argv)
    a.run(a)
