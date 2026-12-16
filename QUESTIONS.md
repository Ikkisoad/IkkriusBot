# Waiting on you

The questions for the owner from [ROADMAP.md](ROADMAP.md), each linked to its item, in the
roadmap's order. Answer after a question, here. Each answer becomes an item in the roadmap (or a
note that it's kept as it is), and its question comes off this list.

**This file is the owner's to edit.** Claude never writes to it while it has changes not yet
committed: the questions of items landed meanwhile wait, and are added once your answers are
taken in. So save, then say so.

**Tier A**
- [N2](docs/roadmap-built.md#n2-the-base-lists-keep-destroyed-bases) (the base lists; built
  11 December 2026). Your choices:
  - The army, scouts and raids go to the *first* enemy base found (usually the main), at its
    depot, as before. Keep that, or send them to the known enemy base nearest to the army?
    Built: the first base found.
- [N3](ROADMAP.md#n3) (the Linux build, `make`, can't link; not built yet). Your choices:
  - Keep the Linux build and fix the Makefile, or drop it: take the Linux steps out of the README
    and RULES.md 18, and remove the `Makefile`? Provisional default: fix it, since the README and
    RULES.md still describe it.
  - If it stays: this PC has no mingw-w64, `make` or WSL (checked 11 December 2026), so a fix
    can't be checked here. May Claude install a toolchain to check it with (MSYS2 from msys2.org,
    an installer of about 100 MB, then its `mingw-w64-i686-gcc` and `make` packages, a few
    hundred MB more; GPL and BSD-style licences), or will you check `make` on a Linux machine
    yourself? Until then N3 waits.

**Tier B**
- [N4](docs/roadmap-built.md#n4-the-docs-say-the-stats-pick-the-strategy-the-bot-always-plays-adaptive) (the docs say the stats pick the strategy; built 11 December 2026 with the
  provisional default, the docs fixed). Your choices:
  - Fix the docs to say the bot always plays Adaptive (MutaHive or HiveTech only when forced), or
    wire `Stats::readStrategy()` in so the bot picks its build per opponent and map from
    `strats-v1.csv`? Provisional default: fix the docs, since Adaptive already learns which
    compositions to play.
- [N5](docs/roadmap-built.md#n5-rulesmd-says-the-stats-file-is-never-committed-it-is) (files committed against RULES.md 14; built
  16 December 2026 with the provisional defaults: everything stays committed and RULES.md 14 and
  16 say so). Your choices:
  - `strats-v1.csv`: keep committing it, as your stats commits have done, and change rule 14 to
    say so, or take it out of git (it stays on disk)? Provisional default: keep committing it.
    Built: kept.
  - `bin/IkkriusBot.exe` and `bin/IkkriusBot_d.exe`: keep them in git, or take them out (they
    stay on disk, and each build stops showing up as a change)? Provisional default: keep them,
    as today. Built: kept, the Release exe in the same commit as its code.
  - The Genetic build's three files in `bin/` (its runs of May 2025) and `strats-v0.csv` (the
    stats from before the enemy race was recorded): keep them in git as a record, or take them
    out (they stay on disk)? Built: kept.

**Tier C**
- [N6](ROADMAP.md#n6) (learning against a Random opponent; not built yet). Your choices:
  - Who is the bot meant to play: the built-in AI on Random, as the README's automatic matches
    set up, or other bots on a ladder or in a tournament (which one)? Provisional default: the
    built-in AI on Random, the only opponent in the stats and logs so far. It decides which games
    count for [N7](ROADMAP.md#n7) and how much N6 matters.
  - Against a Random opponent, should the game's result go to the learning of the race actually
    met, or should Random opponents keep one shared population, as today? Provisional default:
    the race actually met.
- [N7](ROADMAP.md#n7) (Adaptive wins one game in four against Terran; not built yet). Your
  choices:
  - Give each change to how the bot plays a new revision name in the match logs
    (`surplus-pressure-v5` since 24 September 2026), so its games can be told from the last
    build's, or give the bot a version number? Provisional default: a new revision name per
    change, as `queen-air-v4` and `surplus-pressure-v5` were.

**Tier D**

**Tier E**
