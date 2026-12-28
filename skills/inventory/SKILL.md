---
name: inventory
description: What each Baldur's Gate 3 party member carries (from the newest save), and what a trader can stock (from the game files). Use for keep-or-sell advice, finding who holds an item, planning gear swaps, and checking a trader before buying.
allowed-tools: Bash("${CLAUDE_PLUGIN_ROOT}/bin/bg3" *)
---

Read `${CLAUDE_PLUGIN_ROOT}/docs/rules.md` first.

`"${CLAUDE_PLUGIN_ROOT}/bin/bg3" inv [--min Rare] [--kind Armor|Weapon|Object]`

- Groups items by party member, rarity first, with display name and stats name (feed it to the `lookup` skill).
- It does not mark which items are worn (the save stores that in a block this tool can't read yet), and it skips
  the camp chest. So never give a sell list from it alone: first get what each character is wearing from the
  player (a character-sheet screenshot or their list), then leave every worn item out. If you can't learn it, say
  so and don't give a sell list.
- The avatar shows as `avatar (you)`; companions by their origin name.
- Only items on party members are listed, so nothing an NPC holds can leak.
- `saves -n 5` shows which save is newest; ask the player to quicksave first when the question is about right now.
- `"${CLAUDE_PLUGIN_ROOT}/bin/bg3" trader NAME [--min Uncommon]` lists what a trader CAN stock, from the game's
  treasure tables, by rarity. The shelf the player sees is a subset rolled from it: ask them to hover or read the
  screenshot to confirm an item is there before recommending a buy. The save doesn't hold a trader's rolled stock
  where this tool reads (non-party characters live with their level's objects), so this is the best source.
- Before a sale, also check each item against the build plans and anything the player was told to keep; say
  "don't sell" for those.

