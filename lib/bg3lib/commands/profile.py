"""profile: where the player's profile lives and what it says. Read-only: Claude edits the files itself."""
from __future__ import annotations

import argparse

from .. import config, fsio

PLAYER = "player.md"
RUNS = "runs"


def cmd_profile(a: argparse.Namespace) -> None:
    root = config.profile_dir()
    run = a.char if a.char is not None else config.character()
    files = [("player", root / PLAYER)] + ([("run", root / RUNS / f"{run}.md")] if run else [])
    print(f"# profile folder: {root}")
    if not run:
        print("# no playthrough set: pass --char or set `character` in the config to read the run file")
    for kind, path in files:
        if not path.is_file():
            print(f"\n## {kind}: {path}  (MISSING: create it from docs/profile-template.md)")
            continue
        print(f"\n## {kind}: {path}\n")
        print(fsio.read_bytes(path).decode("utf-8", "replace"))


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("profile", help="show the player's profile and spoiler policy (and where the files go)")
    p.add_argument("--char", default=None, help="playthrough (save-folder prefix); default: config `character`")
    p.set_defaults(run=cmd_profile)
