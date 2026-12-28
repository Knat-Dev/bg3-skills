"""recap, log: the story so far, from the save."""
from __future__ import annotations

import argparse

from ..save import dialoglog, journal
from .common import add_save_args, header, save_from, short


def cmd_recap(a: argparse.Namespace) -> None:
    save = save_from(a)
    header(save, "journal steps the player has reached (only reached steps are read, so nothing ahead "
                 "can show), in save order")
    for e in journal.entries(save):
        if (a.quest and a.quest.lower() not in f"{e.title} {e.quest_id}".lower()) or (a.open and e.closed):
            continue
        print(f"\n## {e.title}  [{'closed' if e.closed else 'open'}]  ({e.category})")
        for s in e.steps:
            print("  -", s)


def cmd_log(a: argparse.Namespace) -> None:
    save = save_from(a)
    rows = dialoglog.lines(save)
    if a.speaker or a.grep:
        hits = [i for i, r in enumerate(rows)
                if (not a.speaker or a.speaker.lower() in r.speaker.lower())
                and (not a.grep or a.grep.lower() in r.text.lower())][-a.n:]
    else:
        hits = list(range(max(0, len(rows) - a.n), len(rows)))
    shown = sorted({j for i in hits for j in range(max(0, i - a.context), min(len(rows), i + a.context + 1))})
    header(save, f"dialogue log, {len(rows)} lines in the save (older lines drop out of saves); showing {len(shown)}")
    prev = None
    for j in shown:
        if prev is not None and j != prev + 1:
            print("  ...")
        print(f"  {rows[j].speaker}: {short(rows[j].text, 500)}")
        prev = j


def register(sub: argparse._SubParsersAction) -> None:
    p = sub.add_parser("recap", help="the journal as reached in the save (spoiler-safe)")
    add_save_args(p)
    p.add_argument("--quest", help="only quests whose title or id contains this")
    p.add_argument("--open", action="store_true", help="open quests only")
    p.set_defaults(run=cmd_recap)
    p = sub.add_parser("log", help="the save's dialogue log, filtered by speaker or text")
    add_save_args(p)
    p.add_argument("--speaker", help="part of a speaker name; the player is '(you)'")
    p.add_argument("--grep", help="text the line contains")
    p.add_argument("-n", type=int, default=40, help="last N matches (or lines, with no filter)")
    p.add_argument("-C", "--context", type=int, default=0, help="lines shown around each match")
    p.set_defaults(run=cmd_log)
