# Rules for every bg3 skill

Read these before relaying anything a `bg3` command printed. `bg3` here is `"${CLAUDE_PLUGIN_ROOT}/bin/bg3"`.

## Read-only
- Game files and saves are opened read-only. A save is first copied into the cache and only the copy is read.
- The tool writes only to its cache folder (`fsio.py` refuses any other path; `tests/test_readonly.py` enforces it).
- Never work around this: no edited saves, no files written beside the game.

## Spoilers
- Before relaying anything, read the player's spoiler policy: `bg3 profile` (format in `docs/profile.md`). No
  profile, or a category it doesn't cover: the strictest level, and ask. Gray area: ask first.
- Output can name people, places and items the player hasn't met. Use it to verify; relay only what the policy
  allows for that category.
- `recap` and `inv` are spoiler-safe by construction: they show only reached journal steps and items the party holds.
- `dialog`, `stats`, `item` and `text` read the whole game. Quote only the branch the player is looking at.

## Scope what you report
- Say where a fact came from (game files or the player's save, and which save) and what the data doesn't show.
- Game data is the balanced ruleset; Honour mode overrides are skipped.

## Running
- `"${CLAUDE_PLUGIN_ROOT}/bin/bg3" <command> --help` lists a command's options; the CLI is the source of truth.
- Paths come from env vars or `config.toml` (see `lib/bg3lib/config.py`). If a command says it can't find the game
  or the saves, tell the player which setting to fill in.
- The first run of a command builds its cache (seconds; `dialog` needs a minute or two once). Caches rebuild by
  themselves after a game patch.
