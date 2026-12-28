---
name: dialogue
description: Baldur's Gate 3 dialogue trees from the game files. Use before the player picks a dialogue option, to see what each option leads to, which skill check it rolls, and how much approval each companion gives or takes.
allowed-tools: Bash("${CLAUDE_PLUGIN_ROOT}/bin/bg3" *)
---

Read `${CLAUDE_PLUGIN_ROOT}/docs/rules.md` first: this command reads the whole game, so it can spoil.

`"${CLAUDE_PLUGIN_ROOT}/bin/bg3" dialog "ON-SCREEN LINE" [-d DEPTH] [--flags] [--options]`

- Finds every dialogue file holding the line and prints the tree below it: node kind, text, `ROLL` (type, skill,
  ability), `APPROVAL` per companion.
- `--flags` adds what each node needs (`NEEDS`, e.g. a class tag or story flag) and sets (`SETS`). Class tags like
  `BARD_...` or `ROGUE_...` mean the option only shows for that class.
- `--options` lists every player line in the file, to compare options the player hasn't scrolled to.
- `-> (already shown above)` marks a node printed earlier: several options can share one reply.
- Approval sits on the node that gives it; a reply further down can carry its own, so read the whole branch.
  `none (reaction ... is not in the game data)` means the tag points at nothing: no approval change.
- Roll DCs are not shown. Ask the player for the DC on screen, or say it is unknown.
