# bg3-skills

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.14+](https://img.shields.io/badge/python-3.14%2B-blue.svg)
![No dependencies](https://img.shields.io/badge/dependencies-none-brightgreen.svg)

Ask Claude about your Baldur's Gate 3 run and get answers checked against the game's own files and your saves,
not guessed. A Claude Code plugin; it never writes to the game or your saves.

Ask things like:

```text
I'm in a conversation. Where does each option lead, and who approves? "<paste an option>"
I'm level 7. What does Storm Sorcery give me next level, and which spell should I take?
Is Great Weapon Master worth it with +8 to hit against AC 17?
What's in everyone's bags, and what can I sell?
Recap where my quests stand. No spoilers.
```

Claude picks the right skill, reads the answer from your install, and tells you only what your spoiler policy allows.

## Features

- **Straight from the source.** Stats, items, classes, feats and dialogue are read from your install's `.pak`
  files, so they match your patch, not a wiki snapshot.
- **Read-only.** A save is copied into a cache first and only the copy is opened. A test fails the build if any
  module other than `fsio.py` can write a file.
- **Spoiler policy.** You choose, per category (story, companions, quests, items, bosses, missables, rules),
  whether Claude may tell you freely, only when asked, through hints, or never. With no profile yet, Claude
  assumes the strictest setting and asks.
- **Exact math.** Hit, crit and save odds are computed exactly, not simulated. They cover advantage, bonus dice
  like Bless, and crits that double dice but not modifiers.
- **No dependencies.** Pure Python standard library, including its own LZ4 decoder, with no game data bundled.

## Skills

| Skill | Use it for |
|---|---|
| `bg3:profile` | Your playstyle, answer style and spoiler policy; a short interview on first use |
| `bg3:lookup` | What a spell, passive, status or item does; search all game text |
| `bg3:dialogue` | What a dialogue option leads to: rolls, approval per companion, class-only options |
| `bg3:build` | What each class and subclass grants per level, feats, exact combat odds |
| `bg3:party` | Your party's classes, levels and active statuses, from your newest save |
| `bg3:inventory` | What each party member wears and carries, and what a trader can stock |
| `bg3:story` | A journal recap of only the steps you reached, and the dialogue log |

You rarely call these by name: Claude picks the skill that fits your question. You can also call one directly,
for example `/bg3:profile` to set up your spoiler policy before you start.

## Install

Requires [Claude Code](https://claude.com/claude-code) and Python 3.14 or newer.

Inside Claude Code, run these one at a time:

```
/plugin marketplace add Knat-Dev/bg3-skills
```

```
/plugin install bg3@bg3-skills
```

Or from a terminal:

```sh
claude plugin marketplace add Knat-Dev/bg3-skills
claude plugin install bg3@bg3-skills
```

**Check it works:** start a new session and type `/bg3:party`. Claude should list your party from your newest save.
If it says it can't find the game or your saves, see [Configure](#configure). The first lookup builds a cache in a
few seconds; dialogue search builds its index once, in about a minute.

**Update:** `claude plugin marketplace update bg3-skills`, then `claude plugin update bg3@bg3-skills`, then
restart Claude Code.

**Uninstall:** `claude plugin uninstall bg3@bg3-skills`. Your cache and profile stay where they are (paths under
Configure); delete them if you want them gone.

> [!NOTE]
> As with any plugin, read what it runs before you install it: everything is in `bin/` and `lib/`. It makes no
> network requests and sends no telemetry. What Claude reads with it (game text, your party, your dialogue log)
> enters your conversation like any file Claude reads.

## Configure

Steam installs are found automatically on Linux (native or Proton, including Flatpak Steam), Windows and macOS.
If yours isn't, or to change where things go, create `~/.config/bg3-skills/config.toml`
(Windows: `%APPDATA%\bg3-skills\config.toml`). Each setting can also be an environment variable:

```toml
data_dir    = "~/.steam/steam/steamapps/common/Baldurs Gate 3/Data"  # BG3_DATA_DIR
saves_dir   = "..."                       # BG3_SAVES_DIR: the Story savegames folder
cache_dir   = "~/.cache/bg3-skills"       # BG3_CACHE_DIR: the only folder the tool writes to
character   = "Tav"                       # BG3_CHARACTER: your save-folder prefix, to pick the right playthrough
profile_dir = "~/.config/bg3-skills/profiles"   # BG3_PROFILE_DIR
```

If a command can't find something, its error names the setting to fill in.

## Your profile

Claude keeps two small Markdown files that you can read and edit:

- `player.md`: you across every playthrough (playstyle, answer style, spoiler policy, lessons from your corrections).
- `runs/<character>.md`: this playthrough (difficulty, build plan, choices made, overrides).

Claude writes only what you tell it about yourself and what you correct. Nothing in the profile is a spoiler. The
format is in [docs/profile.md](docs/profile.md).

## How it works

Every skill runs one read-only CLI, `bin/bg3`, and relays what it prints. You can run it yourself:

```console
$ bg3 stats Projectile_Fireball
== Projectile_Fireball  (Fireball)  [Spell_Projectile]  using: -
    Shoot a bright flame from your fingers that explodes upon contact, torching everything in the vicinity.
    UseCosts: ActionPoint:1;SpellSlotsGroup:1:1:3
    SpellRoll: not SavingThrow(Ability.Dexterity, SourceSpellDC())

$ bg3 math --to-hit 6 --ac 17 --damage 2d6+16+1d4 --roll-bonus 1d4
+6 vs AC 17 with 1d4: hit 62.5% (crit 5.0%); damage 2d6+16+1d4: expected 16.41 per attack

$ bg3 math --save-dc 15 --save-bonus 2 --damage 8d6 --half
save DC 15 vs +2: fails 60.0%, succeeds 40.0%
damage 8d6: mean 28.0 on a fail; expected 22.40 per target (half on a save)

$ bg3 class "Storm Sorcery" --levels 6
## Storm Sorcery
  L6: features: Heart of the Storm [HeartOfTheStorm]; Heart of the Storm: Resistance [HeartOfTheStorm_Resistance]
       gain spells: Call Lightning, Sleet Storm, Gust of Wind, Create or Destroy Water, Thunderwave
```

## What it can't do

- **It reads saves, not the live game.** Answers are as of your last save. Live data would need a script extender,
  which this plugin doesn't use.
- **Dialogue roll DCs aren't shown.** The game sets them elsewhere, so read the DC off the screen.
- **English text only**, and the balanced ruleset (Honour mode overrides are skipped).
- **The camp chest isn't listed**, only what party members wear and carry.
- **Per-class levels** of a multiclass character aren't in the save summary, only the total and the class order.

## Development

```
bin/test          # unit tests, the read-only guard, and game-data tests (skipped without the game)
bin/bg3 --help    # the CLI every skill runs; each command has --help
```

```
bin/bg3            CLI entry point
lib/bg3lib/
  config.py        every path, in one place
  fsio.py          the only module that writes, and only into the cache
  formats/         readers for LSPK (.pak, .lsv), LSF, LSX, LOCA and LZ4
  game/            game data: text, stats, templates, origins, approvals, dialogs, quests, progression, feats
  save/            save data: files, summary, party, journal, dialogue log
  rules/           exact dice math
  commands/        one module per group of CLI commands
skills/            one SKILL.md per skill
docs/              rules every skill follows, and the profile format
```

Issues and pull requests are welcome. Keep the read-only guarantee: anything that writes goes through `fsio.py`.

## License

[MIT](LICENSE). Baldur's Gate 3 is © Larian Studios. This project is unofficial, isn't affiliated with Larian,
and contains no game files.
