---
name: story
description: The Baldur's Gate 3 story so far, read from the player's save without spoiling what lies ahead. Use for a recap or "where was I", to see what a quest's journal says now, or to read what was said in a recent conversation.
allowed-tools: Bash("${CLAUDE_PLUGIN_ROOT}/bin/bg3" *)
---

Read `${CLAUDE_PLUGIN_ROOT}/docs/rules.md` first.

| Command | Answers |
|---|---|
| `"${CLAUDE_PLUGIN_ROOT}/bin/bg3" recap [--open] [--quest Q]` | Each quest's journal steps the player has reached, in the game's words. Only reached steps are read. |
| `"${CLAUDE_PLUGIN_ROOT}/bin/bg3" log [--speaker S] [--grep T] [-n N] [-C N]` | The dialogue log: who said what, filtered by speaker or text, with context lines. The player is `(you)`. |

- Both read the newest save: ask the player to quicksave first when they mean "just now".
- The save keeps only the most recent part of the dialogue log; older conversations may be gone.
- For a hint on an open quest, start from `recap`; don't reveal later steps unless the player asks.
