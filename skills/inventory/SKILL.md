---
name: inventory
description: What each Baldur's Gate 3 party member wears and carries (from the newest save), and what a trader can stock (from the game files). Use for keep-or-sell advice, finding who holds an item, planning gear swaps, and checking a trader before buying.
allowed-tools: Bash("${CLAUDE_PLUGIN_ROOT}/bin/bg3" *)
---

Read `${CLAUDE_PLUGIN_ROOT}/docs/rules.md` first.

`"${CLAUDE_PLUGIN_ROOT}/bin/bg3" inv [--min Rare] [--kind Armor|Weapon|Object]`

- For each party member: `worn:` lists every equipped item by slot (any rarity; underwear and camp clothes
  left out), then `carried:` lists the rest of what they hold, pouches and backpacks included, rarity first, with
  display name and stats name (feed it to the `lookup` skill). Worn items never appear under `carried:`.
- A sell list may only use `carried:` lines. If a member shows "worn gear unknown" (the header says so too),
  first get what that character wears from the player (a character-sheet screenshot or their list) and leave it
  out; if you can't learn it, say so and don't give a sell list.
- `(inside Backpack)` means the item sits in that container, not loose in the bag: tell the player which one to open.
- `** story item, can't sell **` marks items traders refuse: leave them out of sell lists and suggest the camp chest.
  The mark says nothing about what the item is for, so don't speculate about it (spoilers).
- The camp chest is not included.
- The avatar shows as `avatar (you)`; companions by their origin name.
- Only items on party members are listed, so nothing an NPC holds can leak.
- `saves -n 5` shows which save is newest; ask the player to quicksave first when the question is about right now.
- `"${CLAUDE_PLUGIN_ROOT}/bin/bg3" trader NAME [--min Uncommon]` lists what a trader CAN stock, from the game's
  treasure tables, by rarity. The shelf the player sees is a subset rolled from it: ask them to hover or read the
  screenshot to confirm an item is there before recommending a buy. The save doesn't hold a trader's rolled stock
  where this tool reads (non-party characters live with their level's objects), so this is the best source.
- Before a sale, also check each item against the build plans and anything the player was told to keep; say
  "don't sell" for those.

