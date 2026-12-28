---
name: party
description: The Baldur's Gate 3 party as of the player's newest save: each member's race, level, classes and subclasses in the order taken, XP, and the statuses active on them. Use before a level-up or build talk, and to check whether a buff or curse is on someone.
allowed-tools: Bash("${CLAUDE_PLUGIN_ROOT}/bin/bg3" *)
---

Read `${CLAUDE_PLUGIN_ROOT}/docs/rules.md` first.

`"${CLAUDE_PLUGIN_ROOT}/bin/bg3" party [--save NAME] [--char CHARACTER] [--all]`

- Classes and levels come from the save's own summary. It lists classes in the order taken but not the levels per
  class: ask the player, or work it out from the level-up history you know.
- Statuses are what was active when the game saved. Engine bookkeeping markers are hidden; `--all` shows them.
  A status with no in-game name prints its id only; `bg3 stats ID` reads its effect.
- The save is the last time the player saved, not the live game. Say which save you read.
