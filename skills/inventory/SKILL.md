---
name: inventory
description: What each Baldur's Gate 3 party member carries, read from the player's newest save. Use for keep-or-sell advice, finding which character holds an item, or planning gear swaps.
allowed-tools: Bash("${CLAUDE_PLUGIN_ROOT}/bin/bg3" *)
---

Read `${CLAUDE_PLUGIN_ROOT}/docs/rules.md` first.

`"${CLAUDE_PLUGIN_ROOT}/bin/bg3" inv [--min Rare] [--kind Armor|Weapon|Object]`

- Groups items by party member, rarity first, with display name and stats name (feed it to the `lookup` skill).
- It does not mark which items are worn, and skips the camp chest: say so, and ask the player before advising to
  sell something that may be equipped.
- The avatar shows as `avatar (you)`; companions by their origin name.
- Only items on party members are listed, so nothing an NPC holds can leak.
- `saves -n 5` shows which save is newest; ask the player to quicksave first when the question is about right now.
