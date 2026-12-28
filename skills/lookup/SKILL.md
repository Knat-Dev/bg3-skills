---
name: lookup
description: Baldur's Gate 3 rules facts from the game's own files. Use to check what a spell, passive, status, feat or item does (damage, cost, cooldown, save, boosts, description) or whether a line or term exists in the game's text.
allowed-tools: Bash("${CLAUDE_PLUGIN_ROOT}/bin/bg3" *)
---

Read `${CLAUDE_PLUGIN_ROOT}/docs/rules.md` first.

| Command | Answers |
|---|---|
| `"${CLAUDE_PLUGIN_ROOT}/bin/bg3" stats NAME` | A stats entry with inheritance resolved, description numbers filled in. NAME is internal (`Target_TAD_BlackHole`) or part of a display name. |
| `"${CLAUDE_PLUGIN_ROOT}/bin/bg3" item QUERY` | Items by display name: rarity, slot, each passive's text, boosts, flavour text. |
| `"${CLAUDE_PLUGIN_ROOT}/bin/bg3" text QUERY` | Every game text containing QUERY. Use it to find exact wording or a name. |

- Stats formulas (`DealDamage(1d4, Force)`, `Distance(6)`) are the game's own; translate them for the player.
- An item's passives are separate stats entries: follow up with `stats PASSIVE_NAME` when the summary is not enough.
