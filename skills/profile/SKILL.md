---
name: profile
description: The Baldur's Gate 3 player's profile and spoiler policy. Use at the start of any BG3 help, before relaying game facts that could spoil, when the player says what they like or don't want spoiled, and when they correct you.
allowed-tools: Bash("${CLAUDE_PLUGIN_ROOT}/bin/bg3" *)
---

`bg3` below is `"${CLAUDE_PLUGIN_ROOT}/bin/bg3"`.

`"${CLAUDE_PLUGIN_ROOT}/bin/bg3" profile [--char CHARACTER]` prints `player.md` and the playthrough's run file,
with their paths, or says which file is missing.

Read `${CLAUDE_PLUGIN_ROOT}/docs/profile.md` for the file format, the spoiler levels and categories, and when to
write. Edit the files yourself at the paths the command prints (create the folder if it is missing).

- Missing profile: answer the question at hand under the strictest policy, then offer the short interview.
- Every other bg3 skill follows the spoiler policy printed here. A run file overrides `player.md`.
- Lessons in the profile are binding: they are the player's own corrections.
