# Roadmap

What is planned for IkkriusBot, a StarCraft: Brood War Zerg bot (BWAPI 4.4.0, BWEM, forked from
STARTcraft), roughly in order. This file is updated as items land.

## Done

- The STARTcraft template by David Churchill and its contributors (the `upstream` history up to
  `c74bda0`, March 2021 – September 2024).
- The fork's first bot: BWEM base tracking, a build-order interface and a 4-Pool that attacks
  (`c5b4782`–`3eaf7fa`, 18–21 May 2025).
- Renamed IkkriusBot; micro modes, avoiding lethal enemies, scouting and the 5- to 8-Pool rushes
  (`3e42845`–`b7de68e`, 21–22 May 2025).
- Win-rate stats per opponent, race and map; the Genetic build (merged from `geneticBuildOrder`)
  and Overpool (`e52634e`–`a404bf7`, 24 May – 1 June 2025).
- Overpool tuned, the architecture docs and RULES.md, and the HiveTech build
  (`94c96a3`–`0f63ef5`, 11–21 September 2026).
- The launcher starts StarCraft and a match; match logs; MutaHive with Queens, Guardians and
  Devourers; surplus expansion and pressure waves; the first regression suites
  (`ae08fe4`–`6074a7a`, 24 September 2026).
- Adaptive becomes the default build: fourteen compositions, timings evolved by a genetic
  algorithm and compositions chosen by a bandit; mining paths kept clear; group and air micro
  (`f5f4317`–`a3d4c3f`, 26 September 2026).
- Guardian siege and containment, surplus defense, Scourge, Nydus, Defilers, broodling hunts, a
  gas budget, learned experiments, safe air morphs and three all-ins (`2acfc11`–`d3a1bb5`,
  26 September 2026).
- The enemy race seen in play is recorded, and `tools/analyze_stats.py` sums up the win rates
  (`0c15e01`, 26 September 2026).
- The army fights only clear wins, or hits and runs on enemy workers, bases and tech
  (`f21b3c6`, 3 October 2026).

## Now

What's waiting on you, then the work queue, ranked in tiers A to E.

Built items' notes will be kept in docs/roadmap-built.md, in this file's order, once the first
item lands: each leaves a one-line stub here that links to them.

Size: **S** is up to a day, **M** a few days, **L** a week or more.

### Waiting on you
The questions for you are in [QUESTIONS.md](QUESTIONS.md). Answer there.

### Work queue (ranked 9 December 2026)
Work goes **top to bottom, one task at a time**. Claude's agents and Codex's tasks count
together, and each runs in its own worktree. An item that touches the same systems as one in
flight, or builds on one, waits for it. Fixes and improvements come first; new strategies and
features come last.

**Claiming.** Before starting an item, add `(being built: <name>)` to its line under **Open
items**, commit and push. Skip items already marked.

**No version number.** The bot has none. Builds are told apart in the match logs by their build
time and a revision name (`revision` in `src/starterbot/MatchLog.cpp`, `surplus-pressure-v5`
since 24 September 2026). Whether each change to how the bot plays gets a new revision name is a
question in [QUESTIONS.md](QUESTIONS.md), with [N7](#n7).

**This project's own rules win.** [RULES.md](RULES.md) and
[docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) come before these: strategy logic lives in a
`BuildOrder` subclass, unit commands go through `Tools::` or `Micro::`, bases come from
`BasesTools`, and a new `.cpp` is added to `visualstudio/StarterBot.vcxproj` too. Its tests and
tools are Python (`tests/`, `tools/`), the project's own choice.
- **Build:** `visualstudio/IkkriusBot.sln`, project StarterBot, **Release | Win32**, which writes
  `bin/IkkriusBot.exe` (from bash:
  `"/c/Program Files/Microsoft Visual Studio/2022/Community/MSBuild/Current/Bin/MSBuild.exe" visualstudio/IkkriusBot.sln -p:Configuration=Release -p:Platform=Win32 -m`).
  A running bot locks the exe: ask before closing StarCraft or the bot, and never stop ones you
  didn't start.
- **Tests:** `python tests/<suite>_regression.py` for each suite, from a Visual Studio developer
  PowerShell (they compile with `cl`). A change to behaviour updates its suite in the same change.
- **Play is the proof.** A change to how the bot plays is judged on logged matches
  (`bin\RunStarterBotAndStarcraft.bat`; `IkkriusBot.exe --once` for one match; `IKKRIUS_STRATEGY`
  or `IKKRIUS_COMP` to force a build or a composition), summed up by `tools/analyze_match.py` and
  `tools/analyze_stats.py`. A clean build alone isn't.

**Effort follows size.**
- **Small changes get a low-effort build** (S items, or a change kept to one or two systems):
  make the change, run the tests that cover it, update the item here, commit, and report. No
  separate review or multi-agent design. You try it in a match and say if it needs a review.
- **Bigger items** (L, or ones that reach across many systems) are reviewed before they're
  reported.
- **A fresh agent for each item,** briefed with the item's text, the files and systems it
  touches, the items it must not do or make harder, these rules, and what to report.

#### Open items
The queue at a glance, in its order. "being built" items are in a worktree now; "after N..."
items wait for that one to land first (they change the same code).

**Tier A**
- N1 (S) - check that all nine regression suites pass, and run them in one command
- N2 (M) - the base lists keep destroyed bases
- N3 (S) - the Linux build (make) can't link

**Tier B**
- N4 (S) - the docs say the stats pick the strategy; the bot always plays Adaptive
- N5 (S) - RULES.md says the stats file is never committed; it is

**Tier C**
- N6 (M) - against a Random opponent, the opening and the timings learn in one shared pool
- N7 (L) - Adaptive wins one game in four against Terran (after N6)

**Tier D**

**Tier E**
- N8 (S) - pool rushes wander instead of attacking a known enemy base

#### Added, by date

**Added 9 December 2026:** the first roadmap, from your request of 9 December 2026 ("Generate
every other projects roadmaps for them to be visible on the dashboard"). Eight items, N1–N8,
from the code's own notes, the win-rate CSV and the match logs, the project's docs and rules
checked against the code, and the Claude sessions of 26–27 September 2026:
- **N1–N3** go in tier A: the tests every later item is checked with (N1), a bug the code
  itself flags (N2), and a build path that can't link (N3).
- **N4** and **N5** are small fixes where the docs or the rules disagree with the code and the
  repo, in tier B.
- **N6** and **N7** go in tier C: the weakest matchup by far (N7), and a gap in how the learning
  is kept against Random opponents that bears on it (N6). N7 waits for N6, which changes the
  same learning code.
- **N8** goes in tier E: a TODO in a build that can't be picked today.
- Nothing in tier D: no source asks for a new strategy.

Checked and not added:
- **Your requests to Codex of 24 September 2026** (the launcher, "it does nothing but gather
  resources", "The bot is hoarding way too many resources", a Queen with every Hydra group and a
  Mutalisk-heavy strategy for Guardians and Devourers, "expand more when hoarding minerals", and
  "sacrifice" units when maxed): all built, in `6074a7a` and the README's Queen, air and surplus
  sections.
- **The Claude sessions of 26–27 September 2026** applied patches made elsewhere ("apply patch",
  "patch and build"); their notes gave N1 and some loose ends. One of them (`game-filter.patch`)
  was for a Laravel app, not this repo, and wasn't applied.
- **`origin/geneticBuildOrder`** has nothing that `main` lacks: it was merged as pull request #2
  (`10f2300`, 1 June 2025). See Loose ends.
- **The two TODOs in `src/starterbot/micro.cpp`** (lines 407–408) look done already; see Loose
  ends.
- **MutaHive's and HiveTech's low win rates** are in Later: they're played only when forced.

#### A. Top priority: crashes, timeouts, broken builds and bugs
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
- <a id="n3"></a>N3. **The Linux build (`make`) can't link (S).** Added 9 December 2026, from the
  README's Linux setup ("**Linux**: `mingw-w64` + `wine` (cross-compiles a Windows `.exe` run
  under Wine)") and RULES.md 18 ("The Linux Makefile uses `find` and picks it up
  automatically"), checked against the `Makefile` by reading it (not run).
  - The Makefile compiles the `.cpp` files under `src/` only. `BasesTools.cpp` lives in
    `visualstudio/` and BWEM in `BWEM/src/`, so neither is built and their functions are
    missing at link. `Units.cpp` is compiled on its own and is also `#include`d by `4Pool.cpp`,
    so `Units::GetNearestEnemyUnit` is defined twice. The Visual Studio project lists BWEM and
    `BasesTools.cpp` and leaves `Units.cpp` out, which is why the Windows build works.
  - The Makefile also builds `visualstudio/BasesTools.cpp` and `BWEM/src/*.cpp`, and `Units.cpp`
    is built once in both builds (`4Pool.cpp` includes `Units.h`, and the Visual Studio project
    lists `Units.cpp`). Its exe is still called `StarterBot.exe`, where Windows builds
    `IkkriusBot.exe`.
  - Whether to keep the Linux build at all is a question in [QUESTIONS.md](QUESTIONS.md); the
    provisional default is to fix it.
  - **Done when:** `make` with mingw-w64 links the bot without errors, and the Visual Studio
    Release | Win32 build still builds.

#### B. Small improvements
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
    the build (a question in [QUESTIONS.md](QUESTIONS.md); then this item grows to M).
  - **Done when:** the README, ARCHITECTURE, BUILD_ORDERS and CONTRIBUTING describe the choice of
    build as `onStart()` makes it.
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
    question in [QUESTIONS.md](QUESTIONS.md).
  - **Done when:** RULES.md, `.gitignore` and what git tracks agree.

#### C. Bigger improvements
- <a id="n6"></a>N6. **Against a Random opponent, the opening and the timings learn in one shared
  pool (M).** Added 9 December 2026, from the README ("Each enemy race has a population of 10
  genomes.") and the code it describes (`src/starterbot/buildorders/Adaptive.cpp:145`: "One
  population per starting race so each race evolves its own timings.").
  - The population is chosen by the enemy's race at the start of the game. Against the built-in
    AI on Random (the README's automatic-match setup) that race is Unknown, so every game so far
    has learned into `bin/learning/adaptive-Unknown.txt`, the only learning file there: the
    timings and the opening composition are learned for all three races at once. Mid-match
    switches already use the race once it has been seen.
  - In the 39 logged games against Terran (the 27 September build), the opening was
    `ZerglingQueenRush` 36 times; Adaptive won 7 of the 39.
  - Against a Random opponent, the race actually met counts: for example, the game's result also
    goes to that race's population and to the opening's choice for that race, so each race's
    learning fills up even when the race is unknown at the start. How exactly is a question in
    [QUESTIONS.md](QUESTIONS.md), with who the bot is meant to play.
  - **Done when:** a `learning_regression.py` check shows a game against a Random opponent that
    turned out to be Terran updating the Terran learning, and after a batch of games against the
    built-in AI on Random, `bin/learning/` holds a population per race.
- <a id="n7"></a>N7. **Adaptive wins one game in four against Terran (L).** Added 9 December
  2026, from the win-rate CSV (`src/starterbot/stats/data/strats-v1.csv`, as committed in
  `f21b3c6`): Adaptive has won 26 of 106 games against Terran, where it won 98 of 123 against
  Zerg and 75 of 130 against Protoss.
  - The 39 logged games against Terran with the race recorded (the 27 September build) went the
    same way: 7 wins. No match has been logged since 27 September, so the 3 October combat change
    (`f21b3c6`) hasn't been played in a logged match yet.
  - **Phase 1, measure:** a batch of games against the built-in Terran AI on the current build,
    then `tools/analyze_match.py` over the losses: when and to what the army dies, floating
    resources, supply blocks, which compositions open and switch, and where the fights happen.
  - **Phase 2, fix** what the logs point at, one cause at a time, each with its regression check
    and its own batch of games. New compositions aren't part of this item.
  - **Done when:** the notes name the causes found, and a batch of at least 40 games against
    Terran on the fixed build wins a larger share than today's 26 of 106, with the logs to show
    it.

#### D. New strategies and features (last)

#### E. Lower priority for now
- <a id="n8"></a>N8. **Pool rushes wander instead of attacking a known enemy base (S).** Added
  9 December 2026, from a TODO in `src/starterbot/buildorders/4Pool.cpp:17`: "When the enemy
  base is already know units are wandering instead of attacking it".
  - The 4- to 7-Pool rushes share `BuildOrderTools::PoolAllIn`, which hands the Zerglings to
    `Micro::BasicAttackAndScoutLoop`. When the enemy base is already known, they go straight for
    it.
  - Lower priority for now: the pool rushes can be played only by changing the factory call in
    `StarterBot::onStart()` (`IKKRIUS_STRATEGY` takes MutaHive and HiveTech), and Adaptive plays
    its own Zergling rush.
  - **Done when:** with a pool rush forced, a logged match shows the Zerglings' first attack
    heading for the known enemy base, and a `micro_regression.py` check covers that choice of
    target.

### Loose ends
Bugs and gaps found while building something else, not fixed on the way.

- `src/starterbot/micro.cpp:407–408`: "Rabge safety - If a ranged unit kills us in two hits,
  don't enter its range" and "Consider enemy lethal range as its range + 2 tiles" look done in
  the function below them: a threat is one that kills in two hits (`damage * 2 >= unitHP`), and
  units keep `range + safeRange` (64 px, two tiles) away. The comments can go once that's
  confirmed.
- `origin/geneticBuildOrder` was merged on 1 June 2025 and can be deleted on GitHub whenever you
  like.
- The README says "The `queen-air-v4` revision identifies this behavior"; the logs have said
  `surplus-pressure-v5` since 24 September 2026.
- `strats-v1.csv` still holds the Genetic build's runs of May 2025: 1,424 games without a win,
  all against Protoss on one map.
- The 26 September build warned about signed/unsigned comparisons in `MapTools.cpp`
  (lines 199–210).

## Later
Ideas outside the queue, not to be started until you say so.

- MutaHive and HiveTech, kept to be forced through `IKKRIUS_STRATEGY`, win far less than Adaptive
  in the CSV: MutaHive 43 of 249 games, HiveTech 46 of 151, Adaptive 199 of 359. Tune them or
  retire them, when you say.
