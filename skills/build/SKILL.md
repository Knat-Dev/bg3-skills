---
name: build
description: Baldur's Gate 3 build planning from the game's rules: what each class and subclass grants per level, feats and their requirements, and exact hit, crit, save and expected-damage odds. Use for level-ups, multiclass plans, feat picks, respecs, and comparing weapons or spells.
allowed-tools: Bash("${CLAUDE_PLUGIN_ROOT}/bin/bg3" *)
---

`bg3` below is `"${CLAUDE_PLUGIN_ROOT}/bin/bg3"`.

Read `${CLAUDE_PLUGIN_ROOT}/docs/rules.md` first, and the player's profile (`bg3 profile`): their playstyle and
answer style shape the pick, and a build tip must not reveal where an item is unless the policy allows it.

- `bg3 class` lists classes, hit points and subclasses. `bg3 class NAME [--levels 3-6] [--multiclass]` shows what
  each level grants: features, resources, spell and passive choices, feat levels, the subclass pick. A subclass name
  prints the base class and the subclass tables. `--multiclass` shows level 1 as a second class.
- `bg3 feat [QUERY]` gives a feat's requirements, text and the passives it adds (`bg3 stats PASSIVE` for the exact
  boosts and conditions).
- `bg3 math` gives exact odds, not simulations. Attacks: `--to-hit N --ac N --damage 2d6+5 [--roll-bonus 1d4]
  [--adv|--dis] [--crit-on 19]`. Saves: `--save-dc N --save-bonus N [--damage 8d6 --half]`. It models natural 20
  and 1 on attacks, dice-only crit doubling, and no automatic results on ordinary saves. Feat trade-offs such as
  Great Weapon Master (-5/+10) are not assumed: put them into `--to-hit` and `--damage` yourself.
- `bg3 party` shows the party's actual classes and levels from the newest save: plan from that, not from memory.

Show the numbers behind a recommendation (what it does, why this pick, why not the alternatives). Say which
numbers came from the game data and which the player gave you (AC, bonuses on screen).
