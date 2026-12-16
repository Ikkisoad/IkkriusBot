# IkkriusBot

A **StarCraft: Brood War** Zerg AI bot built with [BWAPI 4.4.0](https://bwapi.github.io/). IkkriusBot plays its Adaptive build against any opponent, switching Zerg army compositions mid-match and learning its compositions and timings between games. It also tracks match statistics per opponent/map/strategy and keeps other build orders (HiveTech, MutaHive, the pool rushes, Overpool, Genetic) for testing.

> Forked from [STARTcraft](https://github.com/davechurchill/STARTcraft) — the BWAPI C++ starter template.

---

## Features

- **Adaptive compositions** — nine Zerg army compositions that switch mid-match on scouted enemy tech, with step timings evolved by a genetic algorithm and composition choice learned by reinforcement
- **Multiple build orders** — Adaptive is the default; HiveTech and MutaHive are played when `IKKRIUS_STRATEGY` names them. 4-Pool, 5-Pool, 6-Pool, 7-Pool, 8-Pool, Overpool, and Genetic are kept in the code and played only by changing the build `StarterBot::onStart()` picks
- **Micromanagement system** — Aggressive, Defensive, and Neutral modes with smart attack, kite, flee, and scouting routines
- **Base tracking** — BWEM-powered map analysis, expansion finding, and enemy base detection
- **Match statistics** — Win-rate logging per opponent × race × map × strategy to `src/starterbot/stats/data/strats-v1.csv` after every game, summarized by `tools/analyze_stats.py`. The bot doesn't read it to pick its build
- **Replay parser** — Basic replay analysis mode
- **Debug overlay** — Toggleable on-screen display of unit health, commands, bounding boxes, and map data

---

## Requirements

- StarCraft: Brood War **1.16.1**
- **Windows**: Visual Studio 2022 (for building)
- **Linux**: `mingw-w64` + `wine` (cross-compiles a Windows `.exe` run under Wine)

---

## Setup

### 1. Get the StarCraft files

Download and unzip [Starcraft Broodwar 1.16.1 + BWAPI 4.4.0](https://davechurchill.ca/starcraft/files/startcraft/scbw_bwapi440.zip) into the `starcraft/` folder at the repo root.

### 2. Build the bot

**Windows (Visual Studio 2022)**

Open `visualstudio/IkkriusBot.sln` and build the `StarterBot` project in **Release | Win32**. The launcher uses the resulting `bin/IkkriusBot.exe`. Debug builds produce `bin/IkkriusBot_d.exe`.

**Linux (cross-compile)**

```bash
sudo apt install build-essential mingw-w64
sudo dpkg --add-architecture i386 && sudo apt update && sudo apt install wine
make
```

### 3. Run

```bat
bin\RunStarterBotAndStarcraft.bat
```

This launches `IkkriusBot.exe` and then starts StarCraft with BWAPI injected. No Chaoslauncher required. The launcher works from any working directory and checks the required files before starting either program.

If it reports missing files, extract the **StarCraft + BWAPI 4.4.0 bundle** linked above directly into `starcraft/`. A plain StarCraft 1.16.1 installation is not enough: `RunStarcraftWithBWAPI.bat`, `injectory_x86.exe`, `WMode.dll`, and `bwapi-data/` must be present alongside `StarCraft.exe`.

---

### Automatic matches

BWAPI handles map selection and match startup. In `starcraft/bwapi-data/bwapi.ini`, set the existing keys under `[auto_menu]` to:

```ini
auto_menu = SINGLE_PLAYER
race = Zerg
map = maps/BroodWar/aiide/(?)*.sc?
mapiteration = RANDOM
enemy_count = 1
enemy_race = Random
auto_restart = ON
```

This starts a random bundled AIIDE map as Zerg against one computer opponent and starts another match when the game ends. Restart StarCraft after changing these settings. The downloaded bundle defaults to `auto_menu = OFF`, so configure this after a fresh extraction; the local `starcraft/` folder is gitignored.

---

## In-Game Controls

These text commands can be typed in-game while the bot is running (requires `UserInput` flag, enabled by default):

| Key | Action |
|-----|--------|
| `m` | Toggle map debug overlay |
| `a` | Force all combat units to attack |
| `s` | Switch micro mode to Neutral |
| `1` | Set game speed to maximum (speed 0) |
| `2` | Set game speed to fast (speed 8) |
| `3` | Set game speed to normal (speed 32) |
| `4` | Set game speed to slow (speed 128) |

---

## Project Structure

```
IkkriusBot/
├── bin/                        # Compiled executables and launch scripts
├── bin_linux/                  # Linux cross-compile output
├── BWEM/                       # BWEM library (map analysis)
├── src/
│   ├── bwapi/                  # BWAPI headers and client libraries
│   └── starterbot/
│       ├── main.cpp            # Entry point — BWAPI event loop
│       ├── StarterBot.h/.cpp   # Top-level bot class
│       ├── Tools.h/.cpp        # General BWAPI utility helpers
│       ├── MapTools.h/.cpp     # Tile walkability / buildability grids
│       ├── micro.h/.cpp        # Micromanagement routines
│       ├── Units.h/.cpp        # Unit tracking helpers
│       ├── ReplayParser.h/.cpp # Replay mode handler
│       ├── Grid.hpp            # Generic 2D grid template
│       ├── Factory/
│       │   └── BuildOrderFactory.h  # Factory that instantiates build orders
│       ├── buildorders/        # Concrete build order implementations
│       │   ├── Adaptive        # Default build: learned compositions and timings
│       │   ├── HiveTech        # Hydra/Lurker into Hive (IKKRIUS_STRATEGY=HiveTech)
│       │   ├── MutaHive        # Mutalisks into Hive (IKKRIUS_STRATEGY=MutaHive)
│       │   ├── 4Pool – 8Pool   # Zergling rush variants
│       │   ├── Overpool        # Safe expand-into-pool opener
│       │   ├── Genetic         # Self-tuning build-action sequence
│       │   └── BuildOrderTools # Shared helpers for build orders
│       ├── learning/           # BWAPI-free learning core used by Adaptive
│       └── stats/              # Win-rate statistics
│           ├── stats.h/.cpp
│           └── data/           # Win-rate CSVs, written each game and committed
├── visualstudio/               # Visual Studio project files + shared source
│   ├── IkkriusBot.sln
│   ├── BasesTools.h/.cpp       # Base position tracking (BWEM integration)
│   └── src/starterbot/
│       └── BuildOrder.h        # Abstract base class for all build orders
└── starcraft/                  # StarCraft game files (gitignored)
```

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for a full module dependency diagram.

---

## Adding a New Build Order

See [`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md) for a step-by-step guide.

---

## Documentation

| Document | Description |
|----------|-------------|
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | System architecture and module dependency diagram |
| [`docs/BUILD_ORDERS.md`](docs/BUILD_ORDERS.md) | Detailed breakdown of every build order strategy |
| [`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md) | How to add features, coding conventions, and project rules |
| [`RULES.md`](RULES.md) | Quick-reference rules for AI-assisted development |

---

## License

MIT — see [`LICENSE`](LICENSE).

## Match diagnostics and pressure build

The ground HiveTech strategy fields Hydras before Lair, researches Lurkers after
establishing its ranged army, and delays Hive until the economy can support it.
It adds gas at developed bases, Sunken defenses, Hydra range/speed and ground upgrades.
Once maxed (190+ supply) with 800+ spare minerals, both HiveTech and Adaptive spend the
bank on Sunken and Spore Colonies at every mining base (an Evolution Chamber is added for
Spores, more Spores when enemy air is seen), logged as `surplus_defense`.
The army attacks once formed, returns to defend threatened bases, and regroups after
heavy losses. Match results are still needed to tune these heuristics.

Every match automatically writes `bin/logs/match-*.jsonl`, including when running
`bin/updated/IkkriusBot.exe`. On Windows the path is independent of the working directory.
Logs identify the build revision, map and opponent. Snapshots every 120 game frames
record resources and reserves, supply, workers, larvae, army, visible enemies, phase
and decision. Events record unit losses, production outcomes, attacks/regroups and
win/loss. Identical command outcomes are sampled once per 120 frames, so counts are
samples rather than exact failed-command totals. Records flush immediately; interrupted
matches are distinguished from losses.

From the repository root, summarize one match or the entire log directory:

```powershell
python tools/analyze_match.py
python tools/analyze_match.py bin/logs/match-<id>.jsonl
```

The summary includes floating resources, estimated supply-block duration, losses,
production errors and the last state. The enemy race is the one BWAPI reports or, for
Random opponents, the race of enemy units seen during the match; the win-rate CSV records the
same resolved race instead of `Unknown`. Summarize the win-rate CSV per strategy and race
(older `Unknown` rows are grouped by the built-in AI faction names):

```powershell
python tools/analyze_stats.py --strategy Adaptive
python tools/analyze_stats.py --strategy Adaptive --by-opponent
```

In match summaries, raw supply values use BWAPI's doubled units;
summary army supply uses normal game units. Logs remain local and are gitignored.
Delete old logs manually when no longer needed.

The normal launcher installs `bin/updated/IkkriusBot.exe` if it is newer than the
installed executable. Close the old bot before restarting the launcher. An already
running bot cannot acquire the new code or logging.

Run every regression suite with one command, from any shell:

```powershell
python tests/run_all.py
```

It finds Visual Studio's C++ tools and loads them itself when `cl` isn't on PATH, runs the ten
suites, and prints which passed (`python tests/run_all.py micro mining` runs only the suites
whose names contain those words). Each suite can also run on its own, from a Visual Studio
developer PowerShell:

```powershell
python tests/production_regression.py
python tests/defense_regression.py
python tests/micro_regression.py
python tests/logging_regression.py
python tests/queen_air_regression.py
python tests/air_micro_regression.py
python tests/mining_regression.py
python tests/placement_regression.py
python tests/learning_regression.py
python tests/bases_regression.py
```

The build also adds macro Hatcheries when larvae limit production and lowers gas staffing
when gas is oversupplied. Resources committed to a walking builder are reserved centrally,
so unit production cannot consume a queued building's construction cost.
For a bounded automated run, `IkkriusBot.exe --once` exits after one completed match.

Live validation on September 24, 2026 found a queued-building resource bug in an initial
loss on Python. After the reservation fix, the bot won a test against a Terran computer
on Heartbreak Ridge. This is evidence of a working build, not a general win-rate claim;
continue comparing the per-match logs across opponents and maps.

## Queen support and air strategy

MutaHive and HiveTech are available through `IKKRIUS_STRATEGY` (normal matches use
[Adaptive](#adaptive-compositions-and-learning)). The strategies retain separate statistics keys. MutaHive takes the direct Lair/Spire
path, prioritizes Mutalisks, adds Queens, then commits to Hive at eight Mutalisks and
24 Drones on at least two Hatcheries. Greater Spire morphs produce Guardians for ground
siege and Devourers for air cover. The morph policy preserves at least eight completed
Mutalisks, normally fields one Devourer escort, and increases Devourers for visible
combat aircraft. Healthy Mutalisks morph one at a time, with resources reserved
before spending on more production. A cocoon cannot move or fight, so the chosen
Mutalisk first flies to the closest of our bases with nothing that shoots air nearby
(visible enemies or remembered static anti-air), and morphs only once it is there. If no
base is safe it keeps fighting; if it has not arrived within 45 seconds another is picked. Air attack and armor upgrades are included.

HiveTech groups nearby Hydras into squads of up to 12 and requests one Queen per squad.
It replaces lost Queens and holds supply for missing support. A detached Hydra group
also requests its own Queen. Queens catch up behind their assigned groups and cast
Ensnare on clusters of at least three unensnared combat units, or Spawn Broodlings on
valuable valid ground targets. Ensnare counts each of our own attackers under the cloud
as two enemies, so a Queen aims at the part of a clump clear of our units or holds the
cast; our units still inside the impact area step out while the spell is in flight.
Nearby Queens avoid duplicate casts. Parasite uses only
surplus energy. Support is a production target: groups can temporarily lack a Queen
while rebuilding losses or waiting for tech/resources.

### Specialized air micro

Hit-and-run is used only against units with **shorter** range. Against equal or longer
range, backing off during weapon cooldown just gives the enemy free shots, so units
either keep trading or disengage entirely.

- **Guardians** are treated as siege units. They fire from maximum range, prioritizing
  anything that can shoot air, and spend each weapon cooldown stepping out of the reach
  of enemy anti-air they outrange. If an enemy matches their range (e.g. Goliaths with
  Charon Boosters, Carriers, mobile air), they fall back to the Devourer/Mutalisk escort.
  Static defense and starting depots rank with the enemy army, ahead of workers. While
  reloading or approaching, they prefer a max-range perch over unwalkable terrain or above
  the target's cliff level (and outside every known anti-air reach), so ground anti-air
  must path around before it can answer.
- **Guardian containment**: with no target in reach, Guardians siege the enemy's
  expansions first. Between attacks a group of four or more holds the free base closest to
  the enemy main (with its Devourer escort), killing new bases as they start, and while it
  does the strategies keep expanding (`contain_expand`) up to seven mining sites.
- **Leave static defense to Guardians**: while any Guardian is alive, the rest of the army
  ignores targets under enemy colonies/cannons/bunkers/turrets, steps out of their range
  and advances behind the Guardian group instead of toward the enemy main. Static defense
  attacking our own bases is still fought normally.
- **Stay out of static defense we will not kill**: without Guardians, enemy colonies,
  cannons, bunkers and turrets are remembered through the fog of war, and units stay out of
  their reach. An attack enters only when our units near a colony are 1.3x the colony (worth
  12 power each), the colonies covering it and the enemy army nearby. A committed assault is
  held for five seconds and dropped when it falls below 0.9x. Attack targets and map-control
  spots under static defense are replaced with the edge of its reach, where the army gathers.
  Logs record `static_assault`.
- **Mutalisk raids**: while the main army is not attacking, a squad of 3–6 Mutalisks
  raids enemy mineral lines. Raiders prioritize workers, skip targets covered by static
  anti-air, travel as a flock, and send damaged members home to regenerate. The squad
  aborts and avoids a base for a while when local anti-air outweighs it, and moves on
  once a mineral line has no workers left. When the main attack starts, raiders rejoin
  the flock. Logs record `harass_start`, `harass_abort` and `harass_end`.

Lurkers follow nearby Hydra groups, burrow to engage ground targets, hold deployment
through short gaps in contact and weapon cooldowns, then unburrow to rejoin the advance.
The Hive army scales Lurker production with Hydra count, up to 12.

To force either strategy for a reproducible test, launch from PowerShell in the repo:

```powershell
$env:IKKRIUS_STRATEGY = 'MutaHive' # or 'HiveTech'
.\bin\RunStarterBotAndStarcraft.bat
```

Remove that environment variable to return to the Adaptive build. The log summary now
includes accepted Queen spells, Hydra-group support, Lurker deployments and air morphs.
The `queen-air-v4` revision identifies this behavior; prior ground-build wins do not
validate the new air strategy.

## Adaptive compositions and learning

`Adaptive` is the default build. It can play fourteen compositions and switch between them
during a match:

| # | Composition | # | Composition |
|---|-------------|---|-------------|
| 1 | `ZerglingQueenRush` | 8 | `LurkerQueenMuta` |
| 2 | `HydraQueenRush` | 9 | `LingQueenUltra` |
| 3 | `MutaQueenRush` | 10 | `HydraQueenUltra` |
| 4 | `GuardianRush` | 11 | `ScourgeQueenUltra` |
| 5 | `MassMutaDevourer` | 12 | `GuardianAllIn` |
| 6 | `LingMutaQueen` | 13 | `MutaAllIn` |
| 7 | `LingMutaGuardian` | 14 | `LurkerAllIn` |

The three all-ins (12–14) are opening plans that try to land a key unit before the
enemy can defend against it. Each has an `AllInPlan` in `learning/Learning.cpp`:

| All-in | Drone cap | Geysers | Attacks with |
|--------|-----------|---------|--------------|
| `GuardianAllIn` | 20 | 2 | 4 Guardians (plus the Mutalisk escort) |
| `MutaAllIn` | 16 | 1 | 9 Mutalisks |
| `LurkerAllIn` | 16 | 1 | 4 Lurkers (plus Zerglings) |

While an all-in is pending, every tech gate is capped at its drone count and tech steps
do not wait on unit counts (Greater Spire goes down as soon as Hive finishes, Lurker
Aspect as soon as the Den and Lair are ready). Units spend no gas until the key tech has
started. Ling speed, upgrades, extra expansions, Devourers and experiments are skipped.
The army waits at home until the key units are out, then attacks whatever the scouted
odds. It does not retreat from a losing fight. It regroups only once the wave falls
below a quarter of its launch size, or when a base at home is in an emergency. The
bandit learns when all-ins pay off like any other composition. They are only chosen at
the opening: mid-match switching never picks one, and a pending all-in is not switched
away from.

The bot remembers every enemy unit it has seen. It turns them into a tech profile: air,
anti-air, splash, air splash, heavy ground units, small units, static defense, capital
ships, detection, and game phase. Every 10 seconds it re-scores the compositions. It
switches only when another composition beats the current one by the learned margin and
the learned cooldown has passed. Tech buildings already owned make a switch cheaper, so
Ling/Muta/Queen tends to move to Ling/Muta/Guardian rather than start over. Tech and
units already built are kept after a switch.

Two learners decide when and what to build:

- **Genetic algorithm (step timing).** A genome of 30 genes sets when each step
  happens: pool/gas/expansion drone counts, Lair/Den/Spire/Queen's Nest/Hive/Greater
  Spire/Ultralisk Cavern timings, the Lurker research trigger, the rush drone cap,
  drone saturation, the army-to-drone ratio, Queen count, attack and retreat thresholds,
  upgrade timing, switching margin and cooldown, how much to trust the counter
  table, and the opener (hatch first, and when Hive-bound builds take their third).
  Saved populations from older builds load with default values for new genes. Each enemy race has a population of 10 genomes. Each genome plays 2 matches.
  The best 3 then survive, and the rest are rebuilt by tournament selection, uniform
  crossover, and Gaussian mutation.
- **Reinforcement learning (composition choice).** A contextual bandit stores a value
  for each (race + enemy tech signature, composition) pair. At the end of a match, each
  composition that was used receives the match reward, weighted by how long it was
  active. The opening choice explores with UCB and a 10% random pick. Mid-match choices
  use the learned values plus the hand-written counter table.
- **Experiments (off-plan production).** Every 30 seconds after minute 4 there is a 6%
  chance to buy one extra unit or structure that is available and affordable right then,
  even if it is outside the plan (a Spire, Scourge, a Spore, a macro Hatchery, ...). At
  the end of the match every item tried receives the match reward and is compared with
  the average reward of all matches. Items that came before better results are picked more
  often, and items that came before worse results fade out. Experiments are off when
  `IKKRIUS_LEARNING=0`. Logs record `experiment` events.

The reward is mostly win or loss, adjusted by kill/loss score and survival time. Learning
state is saved to `bin/learning/adaptive-<race>.txt`, which is gitignored. Delete that
file to reset learning. Useful controls:

```powershell
$env:IKKRIUS_COMP = 'LingMutaGuardian' # lock a composition (name or 1-14)
$env:IKKRIUS_LEARNING = '0'            # play the best known genome, no exploration or saving
```

In game, type `comp` to show the current plan, `comp <name|1-14>` to lock a composition,
and `comp auto` to hand control back to the learners. The overlay shows the composition,
the current step, the genome generation and index, and the number of switches. Match logs
record `genome`, `composition`, and `learning` events.

Army and economy rules in the Adaptive build:

- **Attack timing**: the army moves out as soon as it has 1.6x the enemy army it has scouted
  (at least 12 supply), without waiting for the evolved attack size. Each idle minute
  since the last attack also lowers that size by 10%, down to half. Retreats are measured
  against the army that left, not the planned size.
- **No wasteful fights**: the army only moves out with at least 1.3x the scouted enemy army
  (`hold_outmatched` otherwise). Only a maxed army, whose bank replaces losses right away,
  attacks at even odds. In local fights, units commit when their group has 1.3x the nearby
  enemy power. They take a fight they don't clearly win only when enemy workers, bases,
  refineries or tech buildings are in reach, and not below 0.75x. Then they hit and run,
  focusing on those targets. Otherwise they withdraw. Lethal static defense is attacked
  only by a group that wins the fight there.
- **Ground movement**: ground units group on their densest cluster (the main body), not
  on the average position of every unit. Only units running ahead of the body wait for
  it. Units behind it keep marching, and the army heads for the known enemy base nearest
  to it.
- **Known bases**: an enemy base is known from the enemy buildings seen in it, each counted
  for the nearest base in its map area (a building out in the open, like a proxy, counts
  on its own). The base stays known while any of them may still stand, and is dropped once
  all of them are destroyed or seen gone. The army, scouts and raids that have no nearer
  target head for the first enemy base found, at its building nearest the base's centre:
  its Hatchery, Nexus or Command Center while that stands. Our own bases leave our list when
  their Hatchery dies, so Overlords stop flying to them. Logs record `enemy_base_added`,
  `enemy_base_dropped`, `our_base_added` and `our_base_lost`.
- **Nydus Canal**: compositions that are at least half ground units go Hive after the
  natural and connect the main to the Hatchery closest to the enemy. Ground units use the
  canal when it cuts their walk (`nydus` events).
- **Defilers**: in very long games (20+ minutes and 150+ supply, or 28+ minutes) that have
  a real ground army, the build adds a Defiler Mound, Consume, Plague and 1–4 Defilers.
  Defilers stay behind the army. They cast Dark Swarm over allies under ranged fire and
  Plague on packed enemies, and they consume idle Zerglings for energy.
- **Scourge**: with a Spire, Scourge are built against scouted enemy air that our
  Mutalisks, Hydras and Devourers cannot cover. Guardian builds in particular need this.
  Scourge avoid Interceptors, and no more are sent at a target than it takes to kill it.
- **Broodling fishing**: any Queen with Spawn Broodlings energy, idle or escorting, flies
  to a valuable ground unit (tanks, Templar, Lurkers, ...) that has little anti-air nearby,
  casts, and returns. A hunt that runs into anti-air is dropped for 45 seconds.
- **Openers**: macro compositions (no rush) open hatch first when the `HatchFirst` gene is 0.5
  or more. The natural goes down at `OpenerHatchDrones` (10-13) drones and the pool follows at
  `PoolDrones`. Compositions that need Hive also take their third base at `EarlyThirdDrones`
  (18-40) drones, without first saturating two bases. Both are evolved like the other genes, and
  logs record `opener` and the `early_third` decision.
- **Drone defense**: when enemy ground units attack a base and the army there cannot win
  (army power below 1.3x the attackers), the nearest Drones fight too. Each Drone counts as
  half a Zergling. The bot pulls only enough Drones to win and never pulls them into a fight
  it would lose even with every Drone. Buildings going up next to the base (cannon or bunker
  rushes) are attacked, and a passing worker scout is ignored. Drones below 16 HP, and Drones
  no longer needed, go back to mining. Logs record `drone_defense`.
- **Zergling squads**: Zerglings are grouped into squads of up to 24 within 8 tiles. Each squad
  makes one scan and one fight decision instead of one per Zergling. A squad out of contact
  gives new orders every 8 frames, with squads taking turns. Focus-fire counts are built once
  per frame, which keeps a large Zergling count inside the frame budget.
- **Queens with the army**: Queens without a Hydralisk group escort the air group, or else the
  ground army's main body (a Ling/Ultralisk army). They trail it by 2 tiles, or 5 tiles when
  out of energy, and move up with it when a spell is ready and enemies are near. A Queen above
  half health walks into cast range of Ensnare and Broodling targets up to 12 tiles away.
- **Infested Command Centers**: a Queen infests an enemy Command Center below half health
  unless more than one anti-air unit guards it. A Command Center we take over is removed from
  the remembered enemy bases and enemy tech (`renegade` event). Infested Command Centers train
  up to 6 Infested Terrans each from spare resources. The Terrans follow the army and detonate
  on static defense, sieged tanks, High Templar, Reavers, Lurkers or packed ground units, never
  on one cheap unit or on top of our own army.
- **Gas staffing**: one gas budget is split across all Extractors. At least 8 drones, and
  at least two thirds of all drones, stay on minerals. Gas is cut back when banked gas far
  exceeds minerals.

### Surplus economy and pressure waves

HiveTech and MutaHive count mining sites separately from macro Hatcheries. With no base threats, at least 24 Drones, 16 army supply, and 1,200 minerals after reservations, they can expand beyond the normal four-site limit, one construction order at a time. Visible enemy attackers near a candidate expansion make that site ineligible.

At 195+ supply with a 200-supply capacity, 1,500 unreserved minerals, available larvae and working production, the bot can commit up to 20 supply (at most a quarter of the army) to a sustained attack. Zerglings come first, then Hydras and surplus Mutalisks. Replacement costs must fit the mineral and gas budgets; eight Mutalisks and all Queens, Lurkers, Guardians, Devourers, workers and Overlords are excluded. Selected attackers keep fighting instead of retreating or waiting for the army to regroup. Queens retain their spell and escort behavior.

Waves stop for base threats, low supply, insufficient replacement funds, lost production, or depletion of the selected attackers. New replacements are not automatically added to a running wave. Match logs record `surplus_expansion`, `pressure_start`, and `pressure_end`; `tools/analyze_match.py` summarizes them. Revision: `surplus-pressure-v5`.
