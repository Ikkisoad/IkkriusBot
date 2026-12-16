# Roadmap: built items

The finished items of [ROADMAP.md](../ROADMAP.md), each word for word as it stood (only its
relative links fixed for this folder), in the roadmap's order. In the roadmap each leaves a
one-line stub that links here. Items only partly built stay in the roadmap in full, and the
questions still open in these notes are gathered in [QUESTIONS.md](../QUESTIONS.md).

## A. Top priority: crashes, timeouts, broken builds and bugs

### N1. Check that all nine regression suites pass, and run them in one command

- <a id="n1"></a>N1. **Check that all nine regression suites pass, and run them in one command
  (S).** Added 9 December 2026, from the Claude sessions of 26–27 September 2026 that landed the
  last patches: "I didn't re-run that test after the rename." (`learning_regression.py`, in
  `d3a1bb5`) and "`python tests/micro_regression.py` failed because it calls `cl` and that isn't
  on PATH in this shell." (the combat patch, committed as `f21b3c6`).
  - The suites compile pieces of the bot with fakes for BWAPI, using `cl` (two fall back to
    `g++`). Most sessions that landed patches ran only some of them, or loaded Visual Studio's
    `vcvars` by hand first. The README lists seven of the nine: `placement_regression.py` and
    `learning_regression.py` are missing.
  - Run every suite once on `main` and fix any that fail. As far as the sessions show, the
    3 October combat change and `learning_regression.py` after its Windows rename were never run.
  - One command runs all nine, loads the Visual Studio build tools itself when `cl` isn't on
    PATH, and says which suites passed. The README names it and all nine suites.
  - **Done when:** that command, started from a plain shell, reports nine suites passed on
    `main`, and the README lists it.
  - ✅ **Built (11 December 2026).** `python tests/run_all.py` runs every `tests/*_regression.py`
    and prints one line per suite (passed, failed with its exit code, or timed out) and a total.
    When `cl` isn't on PATH it finds Visual Studio's C++ tools with `vswhere` and loads
    `vcvars32.bat` for the suites itself, so it works from Git Bash or a plain PowerShell. A
    failed suite prints the last 40 lines of its output; the command exits non-zero if any suite
    fails or runs past 10 minutes. Words after the command pick suites by name
    (`python tests/run_all.py micro mining`).
    - **Nothing to fix:** all nine suites pass on `main` (`50913b4`), the 3 October combat
      change (`micro_regression.py`) and `learning_regression.py` after its rename included. No
      suite leaves files in the repo.
    - **The numbers:** the nine suites take about 19 s together on this PC, 1–4 s each, most of
      it `cl`.
    - **Tests:** the runner itself was checked in a scratch copy with a passing, a failing and a
      hanging fake suite: it reported 1 of 3 passed, showed the failure's traceback, cut the
      hanging one off at its timeout, and exited 1. Run from Git Bash (9 of 9 passed) and from
      a plain PowerShell (2 of 2, with a filter).
    - **Try by hand:** `python tests/run_all.py` from any shell in the repo.
    - **The README** now names the command and lists all nine suites, `placement_regression.py`
      and `learning_regression.py` included.

### N2. The base lists keep destroyed bases

- <a id="n2"></a>N2. **The base lists keep destroyed bases (M).** Added 9 December 2026, from two
  notes in `visualstudio/BasesTools.cpp`: "TODO remove destroyed bases" (line 14) and "Not
  working properly" (line 69, over `VerifyEnemyBases`).
  - **Our bases:** `SetOurBasePosition` only adds a base that has a Hatchery of ours, and nothing
    takes one off. Overlords spread one per base (`OverlordSpread` in `micro.cpp`), so they keep
    flying to a base after it is lost.
  - **Enemy bases:** a known enemy base is dropped only when the one tile at its stored position
    is in sight with no enemy building on it. `GetEnemyBasePosition()` hands the first one on the
    list to the army, the scouts and the raids. The 24 September change stopped it erasing while
    it looped; what else "isn't working" isn't written down, so find that first.
  - A lost base of ours leaves our list. An enemy base is judged by the whole base area (as
    `IsAreaEnemyBase` already does), so a base whose buildings were all killed is dropped, and a
    live one whose buildings sit off the stored tile is kept.
  - **Done when:** a regression suite checks the three cases (our lost base, a destroyed enemy
    base, a live enemy base built off the stored tile), and the notes say what "not working
    properly" was.
  - ✅ **Built (11 December 2026).** The army, the scouts and the raids that have no nearer
    target now head for the depot of the first enemy base found (its Hatchery, Nexus or Command
    Center while that stands), not for the first enemy building ever seen. A base stays known
    while any of its buildings may still stand, and is dropped once all of them are destroyed or
    seen gone; the army then moves on to the next known base instead of wandering. Our own bases
    leave our list when their Hatchery dies, so Overlords stop flying to them.
    - **What "not working properly" was.** From the code and its history:
      - When the note was written (`03cc2a3`, 24 May 2025) the list held BWEM base spots, and
        each enemy building seen was credited to the *first* base within 1280 px in BWEM's order,
        not the one it stood in. A base was dropped as soon as the top-left tile of its depot spot
        was in sight with no enemy building on it, so a base found from a Pylon, a Gateway or an
        off-spot depot was dropped while it still stood. It came back only when another enemy
        building came out of the fog; meanwhile `GetEnemyBasePosition()` returned nothing and the
        army fell back to wandering. The loop also erased from the list it was walking (fixed
        24 September). *Inference:* what was seen then was the target vanishing while the enemy
        base stood, the army switching between attacking and wandering.
      - Since 24 September 2026 (`6074a7a`) the list held the position of every enemy building
        seen, so it stopped being a list of bases: replaying the 725 September match logs, the
        first enemy building seen was a depot in only 105 matches, and over a game the target was
        a depot 31% of the time and some other building 49% (for the other 20% no enemy depot was
        known yet). When the target died, the army went to the next-oldest building seen,
        wherever it was.
      - Also: since `a404bf7` (June 2025) nothing removed a building when it was destroyed;
        enemy Zerg buildings morphed in sight were never listed (394 of 1,895 in the logs); and
        nothing ever took a base off our own list.
    - **How it works now:** `visualstudio/BaseLists.h` (new, no BWAPI or BWEM) keeps the rules.
      Each enemy building is remembered by unit ID when it shows or morphs, and credited to the
      nearest base in its BWEM area (a building in an area with no base, like a proxy, counts on
      its own). It is forgotten when destroyed, when it stops being the enemy's, or when the tile
      it was last seen on is in sight without it; buildings in the fog are assumed to stand. A
      Command Center we infest no longer drops the Barracks around it. `SetOurBasePosition()`
      runs every frame and drops bases whose depot is gone. The two notes are gone from the code.
    - **Logs:** new `enemy_base_added`, `enemy_base_dropped`, `our_base_added` and
      `our_base_lost` events; `tools/analyze_match.py` counts `enemy_bases_found`,
      `enemy_bases_dropped` and `our_bases_lost`.
    - **Tests:** new `tests/bases_regression.py` compiles the real `BasesTools.cpp` functions
      against fakes of BWAPI and BWEM (at `/W4 /WX`): a lost natural leaves our list and comes
      back when retaken; a destroyed enemy base is dropped (and one gone in the fog is kept until
      its tile is seen empty), the target moving to the next base; a live base built off its
      stored tile is kept, by its Cannon. It also checks the old faults: the Nexus is targeted
      rather than the first Pylon seen, a building counts for the nearest base in its area, a
      proxy counts on its own, a refinery turned back into a geyser is forgotten, a Command
      Center flown to the natural counts there. Four rules mutated in a scratch copy each made
      the suite fail. `logging_regression.py` checks the new counts. `python tests/run_all.py`:
      10 of 10 suites pass. The Release | Win32 build has no warnings.
    - **Try by hand:** play a few matches. The army should head for the enemy's depot first,
      not the first Pylon or Bunker spotted, and move on to the next base once one is cleared.
      Overlords should leave a base we lost. In `tools/analyze_match.py`, `enemy_bases_dropped`
      and `our_bases_lost` should be above 0 in games where bases die. Watch for an army stuck on
      a remembered building it can't reach on foot (an island, a lifted Terran building over
      cliffs), a risk that was there before too. Guardian siege may pick different targets: it
      skips depots within 320 px of `GetEnemyBasePosition()`, now the main's depot.
    - **For you to decide:** the army goes to the *first* enemy base found (usually the main),
      as before, not the known base nearest to it; a question in [QUESTIONS.md](../QUESTIONS.md).
      Also chosen here: "the whole base area" is the BWEM area, each building counted for the
      nearest base in it; a base is dropped only once all its known buildings are gone.

## B. Small improvements

### N4. The docs say the stats pick the strategy; the bot always plays Adaptive

- <a id="n4"></a>N4. **The docs say the stats pick the strategy; the bot always plays Adaptive
  (S).** Added 9 December 2026, from the README's features ("Win-rate logging per opponent × race
  × map × strategy, used to pick the best strategy next game"), checked against
  `StarterBot::onStart()`.
  - The code: `onStart()` always picks Adaptive, or MutaHive or HiveTech when `IKKRIUS_STRATEGY`
    names them. `Stats::readStrategy()` is never called; `onEnd()` still writes each result to
    `strats-v1.csv`.
  - The docs say otherwise in four places: the README's features; `docs/ARCHITECTURE.md` ("reads
    historical stats to pick the best build order for the opponent/map", and a game-start flow
    and a note saying Overpool is hardcoded); the "Strategy Selection" note in
    `docs/BUILD_ORDERS.md` (Overpool hardcoded); and `docs/CONTRIBUTING.md` ("Currently
    `StarterBot::onStart()` hardcodes `BuildOrderType::Overpool`", and step 5 of adding a build
    order). ARCHITECTURE's module diagram also stops at the pool rushes, Overpool and Genetic.
  - The docs say what the code does (provisional default), or the stats are wired in to choose
    the build (a question in [QUESTIONS.md](../QUESTIONS.md); then this item grows to M).
  - **Done when:** the README, ARCHITECTURE, BUILD_ORDERS and CONTRIBUTING describe the choice of
    build as `onStart()` makes it.
  - ✅ **Built (11 December 2026), with the provisional default: the docs say what the code
    does.** No code changed.
    - **How the build is chosen** (as `onStart()` does it): Adaptive, unless `IKKRIUS_STRATEGY`
      is exactly `MutaHive` or `HiveTech` (case-sensitive; any other value plays Adaptive). The
      pool rushes, Overpool and Genetic are still in `BuildOrderFactory` but are played only by
      changing `selectedBuildOrder` in `onStart()`. Inside Adaptive, `IKKRIUS_COMP` locks a
      composition (a name or 1–14) and `IKKRIUS_LEARNING=0` plays without exploring.
      `onEnd()` writes each result to `strats-v1.csv`; only `tools/analyze_stats.py` reads it.
    - **README:** the opening line and the features say Adaptive is the default and the stats
      aren't read to pick the build; the project tree lists Adaptive, HiveTech, MutaHive and
      `learning/` (Genetic is no longer called "Adaptive").
    - **ARCHITECTURE:** the module diagram has Adaptive, HiveTech, MutaHive and the Learning
      module; strategy selection, the factory, the Stats section and the game-start flow follow
      `onStart()` and `onEnd()`; the "hardcoded to Overpool" notes are gone.
    - **BUILD_ORDERS:** "Strategy Selection" is a table of the `IKKRIUS_STRATEGY` values and
      the build each plays, with a note that the stats don't choose it.
    - **CONTRIBUTING:** step 5 of adding a build order is now "Make it playable" (an
      `IKKRIUS_STRATEGY` value in `onStart()`, or a new default); "Wiring adaptive strategy
      selection" became "Reading the stats" (`tools/analyze_stats.py`). Whether the stats file
      is committed (its "gitignored" line, and RULES.md 14) is left to N5.
    - **Tests:** none (docs only). The four files and RULES.md were searched for readStrategy,
      hardcode, Overpool, best strategy, bootstrap, wire, pick and select; every hit left is
      accurate.
    - **Try by hand:** read the README's features and BUILD_ORDERS' Strategy Selection.
    - **For you to decide:** whether the stats should pick the build after all (the question
      on N4 in [QUESTIONS.md](../QUESTIONS.md) stays open; that would be a new item).

### N5. RULES.md says the stats file is never committed; it is

- <a id="n5"></a>N5. **RULES.md says the stats file is never committed; it is (S).** Added
  9 December 2026, from RULES.md 14: "**Stats files are gitignored.**
  `src/starterbot/stats/data/*.csv` is never committed."
  - `strats-v1.csv` is tracked, so `.gitignore` doesn't apply to it. Fourteen commits since
    11 September 2026 updated it, four of them named for it ("Refresh strategy matchup stats",
    "Update Adaptive matchup stats", ...).
  - `bin/IkkriusBot.exe` and `bin/IkkriusBot_d.exe` are tracked too, and every build changes them
    (the sessions of 26 September asked each time whether to include them). So are the Genetic
    build's three files in `bin/` that `.gitignore` lists as runtime data.
  - Either the rule says these are committed on purpose (provisional default, as your stats
    commits have done), or they come out of git with `git rm --cached` and stay on disk. A
    question in [QUESTIONS.md](../QUESTIONS.md).
  - **Done when:** RULES.md, `.gitignore` and what git tracks agree.
  - ✅ **Built (16 December 2026), with the provisional defaults: they stay committed, and the
    rules say so.** No code changed, and nothing came out of git.
    - **RULES.md 14** is now "The win-rate stats are committed": `strats-v1.csv` is the record of
      every game played, committed when it has new games (on its own or with the change they were
      played on); `strats-v0.csv` (before the enemy race was recorded) and the Genetic build's
      three files in `bin/` (its runs of May 2025) are kept the same way; `bin/learning/` and
      `bin/logs/` stay local and gitignored.
    - **RULES.md 16** adds that the bot it builds is committed: `bin/IkkriusBot.exe` (Release |
      Win32) in the same commit as the code it was built from, as N2's commit did, and
      `bin/IkkriusBot_d.exe` (Debug) whenever it is rebuilt.
    - **`.gitignore`** no longer lists `src/starterbot/stats/data/*.csv` or the Genetic build's
      three files; a comment says they are committed on purpose. `bin/game_stats.csv`, which
      nothing writes or tracks, stays ignored.
    - **The docs:** the README's project tree, BUILD_ORDERS' Genetic "Output Files" and
      CONTRIBUTING's "Working with Statistics" called these files gitignored; they now say
      committed.
    - **Tests:** none (rules and docs only). `git ls-files -ci --exclude-standard`, which lists
      tracked files that `.gitignore` would exclude, listed five files before and none after.
    - **Try by hand:** read RULES.md 14 and 16.
    - **For you to decide:** the N5 question in [QUESTIONS.md](../QUESTIONS.md) stays open, now
      with a third choice: the Genetic build's three files and `strats-v0.csv`, kept in git as a
      record (built) or taken out.

## C. Bigger improvements

## D. New strategies and features (last)

## E. Lower priority for now
