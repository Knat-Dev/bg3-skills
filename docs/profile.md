# Player profile

The profile is how every bg3 skill knows the player: what they like, how they want answers, and what they don't
want spoiled. Claude writes it; the player can read and edit it. `bg3 profile` prints it and says where it lives.

Two files, in the folder `bg3 profile` names (setting `profile_dir`):

| File | Holds | Lifetime |
|---|---|---|
| `player.md` | Who the player is across games: playstyle, answer style, spoiler policy | Every playthrough |
| `runs/<character>.md` | This playthrough: difficulty, party, build plan, story choices made, overrides | One playthrough |

A run file wins over `player.md` where both speak.

## Spoiler policy

Each category gets one level:

| Level | Meaning |
|---|---|
| `free` | Say it whenever it helps |
| `asked` | Only when the player asks for it directly |
| `hints` | Hint ladder: a nudge first, then more only if they ask again |
| `never` | Don't reveal it, even when asked; say there's a spoiler and let them confirm a one-off exception |

| Category | Covers |
|---|---|
| `story` | Plot, twists, who people really are, what happens next |
| `companions` | Companion arcs and fates. Option `warn_before_decisions`: say "big decision ahead" before one, without saying why |
| `quests` | How to solve a quest, where to go next |
| `items` | Where items are and how to get them |
| `bosses` | A fight's mechanics before the player has seen them |
| `missables` | What can be missed or is on a timer. `asked` still allows "finish X first" without saying what is missed |
| `rules` | Builds, classes, spells, feats, game rules |

No profile, or a category missing from it: treat it as `never` and ask the player before answering. Ask too in gray
areas (a build tip that names where an item is, an answer that reveals an area exists).

## Template

```markdown
# BG3 player profile

## Spoiler policy
| Category | Level | Notes |
|---|---|---|
| story | never | |
| companions | never | warn_before_decisions: yes |
| quests | hints | |
| items | asked | |
| bosses | asked | |
| missables | asked | |
| rules | free | |

## Exceptions
<!-- one-off permissions, with date and scope: "2026-12-28: may say whether X's quest has a timer" -->

## Playstyle
<!-- likes, dislikes, games they loved and why, difficulty they enjoy -->

## Answer style
<!-- how they want answers: short or detailed, tables, the reasons behind picks -->

## Lessons
<!-- corrections the player made, each with the reason: "Ask before recommending a respec: they dislike stealth builds" -->
```

The run file uses the same headings it needs (often `Spoiler policy` overrides, `Playthrough`, `Build plan`,
`Choices made`, `Lessons`).

## When to write

- **First use** (`bg3 profile` reports a missing file): ask a short interview, at most five questions, and write
  what they answer. Start with the spoiler policy (show the table and its defaults), then playstyle, then answer
  style. Answer their actual question first if they asked one; the interview never blocks help.
- **The player states something about themselves** ("I hate stealth", "spoil boss fights, I don't care"): write it
  in the right section, in their words where short.
- **The player corrects you**: add a Lesson with what went wrong and the reason, so it never happens again.
- Write nothing else: no guesses about what they might like, no story content. The profile itself must stay
  spoiler-free, since the player reads it.
