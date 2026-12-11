# Architecture

This document describes the high-level structure of IkkriusBot and how its modules interact.

---

## Entry Point

`src/starterbot/main.cpp` connects to BWAPI and runs the game loop. It instantiates either a `StarterBot` (live game) or a `ReplayParser` (replay mode), then dispatches every BWAPI event to the appropriate handler method.

```
main()
 ├── BWAPI::BWAPIClient.connect()  — blocks until StarCraft is running
 └── game loop
      ├── PlayGame()   → StarterBot
      └── ParseReplay() → ReplayParser
```

---

## Module Dependency Diagram

```mermaid
flowchart TD
    main["main.cpp\n(entry point)"]
    StarterBot["StarterBot\n(top-level bot)"]
    BuildOrder["BuildOrder\n(abstract base)"]
    Factory["BuildOrderFactory\n(singleton factory)"]
    Adaptive["Adaptive\n(default build)"]
    HiveTech["HiveTech"]
    MutaHive["MutaHive"]
    Learning["Learning namespace\n(genome + bandit, no BWAPI)"]
    Pool4["4Pool"]
    Pool5["5Pool"]
    Pool6["6Pool"]
    Pool7["7Pool"]
    Pool8["8Pool"]
    Overpool["Overpool"]
    Genetic["Genetic"]
    Micro["Micro namespace\n(micromanagement)"]
    MapTools["MapTools\n(tile grids)"]
    BasesTools["BasesTools\n(base tracking)"]
    BWEM["BWEM\n(map analysis lib)"]
    Tools["Tools namespace\n(BWAPI helpers)"]
    Stats["Stats namespace\n(win-rate CSV)"]
    ReplayParser["ReplayParser"]
    BWAPI["BWAPI"]

    main --> StarterBot
    main --> ReplayParser
    StarterBot --> Factory
    StarterBot --> MapTools
    StarterBot --> BasesTools
    StarterBot --> Stats
    Factory --> BuildOrder
    Factory --> Adaptive & HiveTech & MutaHive
    Factory --> Pool4 & Pool5 & Pool6 & Pool7 & Pool8 & Overpool & Genetic
    Adaptive & HiveTech --> BuildOrder
    MutaHive --> HiveTech
    Adaptive --> Learning
    Adaptive & HiveTech --> Micro
    Adaptive & HiveTech --> Tools
    Adaptive & HiveTech --> BasesTools
    Pool4 & Pool5 & Pool6 & Pool7 & Pool8 & Overpool & Genetic --> BuildOrder
    Pool4 & Pool5 & Pool6 & Pool7 & Pool8 & Overpool --> Micro
    Pool4 & Pool5 & Pool6 & Pool7 & Pool8 & Overpool --> Tools
    Pool4 & Pool5 & Pool6 & Pool7 & Pool8 & Overpool --> BasesTools
    Genetic --> Micro
    Genetic --> Tools
    Micro --> BWAPI
    MapTools --> BWAPI
    BasesTools --> BWEM
    BasesTools --> BWAPI
    BWEM --> BWAPI
    Tools --> BWAPI
    Stats --> BWAPI
```

---

## Core Modules

### `StarterBot` — [`src/starterbot/StarterBot.h`](../src/starterbot/StarterBot.h)

The top-level orchestrator. Implements all BWAPI event callbacks (`onStart`, `onFrame`, `onEnd`, `onUnitCreate`, etc.) and delegates to the active `BuildOrder`, `MapTools`, `BasesTools`, `Micro`, and `Stats`.

Key responsibilities:
- **Strategy selection** — On `onStart`, picks `Adaptive`, or `MutaHive`/`HiveTech` when the `IKKRIUS_STRATEGY` environment variable names one, then delegates to `BuildOrderFactory::Create()`. The win-rate stats are not read; `onEnd` only writes the result to them
- **Supply management** — `buildAdditionalSupply()` runs every frame to prevent supply blocks
- **Enemy base tracking** — `onUnitShow()` infers enemy base location from visible enemy buildings
- **Debug overlay** — draws unit health bars, bounding boxes, and commands when in debug mode

### `BuildOrder` — [`visualstudio/src/starterbot/BuildOrder.h`](../visualstudio/src/starterbot/BuildOrder.h)

Abstract base class that all strategies inherit. Defines the event contract:

| Method | Trigger |
|--------|---------|
| `onStart()` | Match begins |
| `Execute()` | Called every frame (pure virtual) |
| `onEnd(bool)` | Match ends |
| `OnUnitCreate(unit)` | Unit created (in queue) |
| `onUnitComplete(unit)` | Unit finishes construction |
| `onUnitShow/Hide/Morph/Destroy/Renegade(unit)` | Unit state changes |
| `onSendText(text)` | In-game chat command |
| `GetName()` | Strategy name string (pure virtual) |

All concrete build orders use the **singleton pattern** (`static Instance()` method).

### `BuildOrderFactory` — [`src/starterbot/Factory/BuildOrderFactory.h`](../src/starterbot/Factory/BuildOrderFactory.h)

Simple static factory. Maps `BuildOrderType` enum values to their singleton instances.

Available types: `FourPool`, `FivePool`, `SixPool`, `SevenPool`, `EightPool`, `Genetic`, `Overpool`, `HiveTech`, `MutaHive`, `Adaptive` (default). `StarterBot::onStart()` asks only for `Adaptive`, `MutaHive` or `HiveTech`; the others are played by changing the type it passes.

`Adaptive` depends on the BWAPI-free `Learning` module ([`src/starterbot/learning/Learning.h`](../src/starterbot/learning/Learning.h)), which holds the composition specs, the timing genome and genetic algorithm, and the composition bandit.

### `Micro` namespace — [`src/starterbot/micro.h`](../src/starterbot/micro.h)

Provides unit-level micromanagement primitives:

| Function | Description |
|----------|-------------|
| `SetMode / GetMode` | Switch between `Aggressive`, `Defensive`, `Neutral` |
| `SmartAttackUnit` | Attack a target with cooldown awareness |
| `SmartKiteTarget` | Ranged unit kiting logic |
| `SmartFleeUntilHealed` | Melee retreat when low HP |
| `SmartScoutMove / ScoutAndWander` | Scout movement patterns |
| `SmartAvoidLethalAndAttackNonLethal` | Group engagement: commit, hit-and-run (only for enemy economy or tech) or withdraw, then focus fire |
| `AssessLocalFight` | Nearby friendly vs. enemy power and ally center (thresholds in `CombatPolicy::AssessEngagement`) |
| `ChooseFocusTarget` | Shared target choice: threats first, then targets allies already hit, weakest, closest |
| `FallBack` | Step away from a threat while drifting toward the group |
| `GatherMinerals / GatherResources` | Worker assignment |
| `unitAttack / attack` | Batch attack commands |
| `BasicAttackAndScoutLoop` | Default frame-by-frame combat loop; leading units wait for the army |
| `HiveTechMicroLoop` | HiveTech/MutaHive army control (Hydra groups, Queens, air units, raid squad) |
| `MutaliskRaidLoop` | Small-flock worker harassment that avoids static anti-air |
| `GuardianAssaultLoop` | Siege from max range; reposition out of anti-air reach during cooldown |
| `Retreat / Flee` | Fallback movement |

### `MapTools` — [`src/starterbot/MapTools.h`](../src/starterbot/MapTools.h)

Builds and maintains grid data about the map:

- `m_walkable` — tile walkability
- `m_buildable` — tile buildability
- `m_depotBuildable` — valid depot placement (respects resource buffers)
- `m_lastSeen` — last frame each tile was visible to us

Provides `isBuildable`, `isWalkable`, `isExplored`, `isVisible` queries and an optional debug map draw toggled by the `m` key command.

### `BasesTools` — [`visualstudio/BasesTools.h`](../visualstudio/BasesTools.h)

Tracks base positions using **BWEM** analysis:

- Caches all BWEM base positions at game start (`CacheBWEMBases`)
- Identifies our main, natural, 3rd, 4th, and 5th bases
- Tracks known enemy bases from the enemy buildings seen in them, and drops a base once all
  its buildings are gone (`VerifyEnemyBases`, each frame); `GetEnemyBasePosition()` is the
  first one still standing, at its building nearest the base's centre
- Lists our bases with a depot of ours, and takes off the ones we lose (`SetOurBasePosition`)
- Keeps the rules for both lists in [`visualstudio/BaseLists.h`](../visualstudio/BaseLists.h),
  without BWAPI or BWEM, so `tests/bases_regression.py` checks them
- Finds the next optimal expansion position (`GetNextExpansionPosition`)
- Provides draw helpers for debug overlay

### `Stats` namespace — [`src/starterbot/stats/stats.h`](../src/starterbot/stats/stats.h)

Persists match results to `src/starterbot/stats/data/strats-v1.csv`. Format:

```
opponent,opponentRace,mapHash,strategy,games,wins
```

- `updateWinRateFile()` — appends or updates the relevant row after every game (called from `StarterBot::onEnd()`).
- `readStrategy()` — returns the strategy with the highest win rate for an opponent+map combination, falling back to best win rate against the opponent's race. Nothing calls it: the build is not chosen from the stats.

The bot only writes the CSV. `tools/analyze_stats.py` reads it and summarizes win rates per strategy and race (or per opponent).

### `Tools` namespace — [`src/starterbot/Tools.h`](../src/starterbot/Tools.h)

General-purpose BWAPI helpers used by build orders and micro:

- Unit counting and querying (`CountUnitOfType`, `GetUnitOfType`)
- Building placement (`TryBuildBuilding`, `BuildBuildingOptimal`)
- Unit training and morphing (`TrainUnit`, `MorphLarva`)
- Research (`ResearchUpgrade`, `ResearchTech`)
- Supply calculation (`GetTotalSupply`)
- Debug drawing (`DrawUnitHealthBars`, `DrawUnitCommands`, `DrawUnitBoundingBoxes`)

### `BWEM` — [`BWEM/`](../BWEM/)

Third-party Brood War Easy Map library. Provides terrain analysis, chokepoint detection, base location discovery, and area connectivity. Used exclusively through `BasesTools`.

---

## Data Flow — Game Start

```
onStart()
  └── pick the build: Adaptive, or IKKRIUS_STRATEGY = MutaHive | HiveTech
  └── BasesTools::Initialize()
  └── BuildOrderFactory::Create(selectedBuildOrder)
  └── MapTools::onStart() + BasesTools::FindExpansions()
  └── MatchLog::Start(build name)
  └── currentBuildOrder->onStart()
        └── Adaptive: loads bin/learning/adaptive-<race>.txt, takes this game's genome,
            picks the opening composition (or the one IKKRIUS_COMP locks)
```

> [!NOTE]
> The build is not chosen from the win-rate stats. `onEnd()` writes each result to `strats-v1.csv` through `Stats::updateWinRateFile()`, and only `tools/analyze_stats.py` reads it; `Stats::readStrategy()` is not called. Any other `IKKRIUS_STRATEGY` value plays `Adaptive`.

---

## Data Flow — Each Frame

```
onFrame()
  └── BasesTools::SetOurBasePosition() + VerifyEnemyBases()
  └── MapTools::onFrame()
  └── StarterBot::buildAdditionalSupply()
  └── currentBuildOrder->Execute()
        └── Tools::* (build, morph, train)
        └── Micro::BasicAttackAndScoutLoop() or custom micro
```
