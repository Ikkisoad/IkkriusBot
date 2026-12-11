"""Check how BasesTools keeps its base lists: our lost bases leave ours, and an enemy base is judged by
all of its buildings, not by the one tile it was stored on.

Compiles the real functions from visualstudio/BasesTools.cpp against small fakes of BWAPI and BWEM.
Run from a VS developer prompt: python tests/bases_regression.py
"""
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
text = (ROOT / 'visualstudio/BasesTools.cpp').read_text()
bot = (ROOT / 'src/starterbot/StarterBot.cpp').read_text()


def function(signature, source=None):
    source = text if source is None else source
    start = source.index(signature)
    end = source.index('{', start) + 1
    depth = 1
    while depth:
        depth += (source[end] == '{') - (source[end] == '}')
        end += 1
    return source[start:end]


# The bot calls BasesTools where the lists change: a building shown or morphed is remembered, a
# destroyed one is forgotten, and both lists are checked every frame.
assert 'BasesTools::RememberEnemyBuilding(unit)' in function('void StarterBot::onUnitShow', bot)
assert 'BasesTools::RememberEnemyBuilding(unit)' in function('void StarterBot::onUnitMorph', bot)
assert 'BasesTools::ForgetEnemyBuilding(unit)' in function('void StarterBot::onUnitDestroy', bot)
frame = function('void StarterBot::onFrame', bot)
assert 'BasesTools::SetOurBasePosition()' in frame and 'BasesTools::VerifyEnemyBases()' in frame

source = r'''
#include <algorithm>
#include <iostream>
#include <set>
#include <string>
#include <utility>
#include <vector>
namespace BWAPI {
struct Position {
    int x=0, y=0;
    bool operator==(const Position& other) const { return x==other.x && y==other.y; }
    bool operator!=(const Position& other) const { return !(*this==other); }
};
namespace Positions { const Position None{32000,32032}; }
struct TilePosition {
    int x=0, y=0;
    TilePosition() = default;
    TilePosition(int tx, int ty) : x(tx), y(ty) {}
    explicit TilePosition(Position p) : x(p.x/32), y(p.y/32) {}
};
struct UnitType {
    bool building=false, depot=false;
    bool isBuilding() const { return building; }
    bool isResourceDepot() const { return depot; }
};
struct Player {
    bool enemy=false;
    bool isEnemy(Player* other) const { return other && other->enemy; }
};
struct Game;
struct FakeUnit {
    int id=0; UnitType type; Player* player=nullptr; Position position; int width=2, height=2; bool alive=true;
    int getID() const { return id; }
    UnitType getType() const { return type; }
    Player* getPlayer() const { return player; }
    Position getPosition() const { return position; }
    bool Covers(TilePosition tile) const {
        return tile.x >= (position.x - width*16)/32 && tile.x <= (position.x + width*16 - 1)/32 &&
               tile.y >= (position.y - height*16)/32 && tile.y <= (position.y + height*16 - 1)/32;
    }
    bool exists() const;
};
using Unit=FakeUnit*;
struct Game {
    Player us, them{true}, nobody;
    std::vector<Unit> units;
    std::set<std::pair<int,int>> visible;
    Player* self() { return &us; }
    bool isVisible(TilePosition tile) const { return visible.count({tile.x, tile.y}) > 0; }
    // Like BWAPI: units out of sight can't be accessed, so they don't "exist" for us.
    Unit getUnit(int id) const {
        for (auto unit : units) if (unit->id == id) return unit;
        return nullptr;
    }
    std::vector<Unit> getUnitsOnTile(TilePosition tile) const {
        std::vector<Unit> found;
        for (auto unit : units) if (unit->exists() && unit->Covers(tile)) found.push_back(unit);
        return found;
    }
    void See(int x0, int y0, int x1, int y1) {
        for (int x = x0; x <= x1; ++x) for (int y = y0; y <= y1; ++y) visible.insert({x, y});
    }
} game;
Game* Broodwar=&game;
bool FakeUnit::exists() const {
    return alive && (player == &game.us || game.isVisible(TilePosition(position)));
}
}

// BWEM: map areas as tile rectangles, each with its bases.
struct FakeBase {
    BWAPI::Position center;
    const BWAPI::Position& Center() const { return center; }
};
struct FakeArea {
    int x0, y0, x1, y1;
    std::vector<FakeBase> bases;
    const std::vector<FakeBase>& Bases() const { return bases; }
};
struct FakeMap {
    std::vector<FakeArea> areas;
    const FakeArea* GetNearestArea(BWAPI::TilePosition tile) const {
        for (const auto& area : areas)
            if (tile.x >= area.x0 && tile.x <= area.x1 && tile.y >= area.y0 && tile.y <= area.y1) return &area;
        return areas.empty() ? nullptr : &areas.back();
    }
} bwem;

std::vector<std::pair<std::string, std::string>> logged;
namespace MatchLog {
void Event(const std::string& kind, const std::string& detail) { logged.push_back({kind, detail}); }
}

#include "BaseLists.h"
static BaseLists::EnemyBases<BWAPI::Position> enemyBases;
std::vector<BWAPI::Position> ourBasePositions;
static std::vector<BWAPI::Position> loggedEnemyBases;
static std::vector<BWAPI::Position> allBasePositions;

namespace BasesTools {
'''
for signature in ('static void LogBaseChanges(', 'static bool IsEnemyBuilding(', 'static BWAPI::Position EnemyBaseOf(',
                  'void RememberEnemyBuilding(', 'void ForgetEnemyBuilding(', 'void SetOurBasePosition()',
                  'const std::vector<BWAPI::Position>& BasesTools::GetAllOurBasePositions()',
                  'void BasesTools::VerifyEnemyBases()', 'BWAPI::Position GetEnemyBasePosition()',
                  'void RemoveEnemyBasePosition(', 'const std::vector<BWAPI::Position>& GetAllEnemyBasePositions()'):
    source += function(signature).replace('BasesTools::', '') + '\n'
source += r'''
}

int failures = 0;
void Check(bool ok, const char* what) {
    if (!ok) { std::cout << "FAILED: " << what << "\n"; ++failures; }
}
bool Logged(const std::string& kind, const std::string& detail) {
    return std::find(logged.begin(), logged.end(), std::make_pair(kind, detail)) != logged.end();
}
bool Listed(BWAPI::Position base) {
    const auto& bases = BasesTools::GetAllEnemyBasePositions();
    return std::find(bases.begin(), bases.end(), base) != bases.end();
}
BWAPI::Unit Add(int id, BWAPI::Player* player, BWAPI::Position at, bool depot = false, int width = 2, int height = 2) {
    auto unit = new BWAPI::FakeUnit{id, {true, depot}, player, at, width, height};
    BWAPI::game.units.push_back(unit);
    return unit;
}

int main() {
    using namespace BWAPI;
    // Enemy main (tiles 0-39, depot spot at tile 10,10), enemy natural (tiles 40-59, two bases in one
    // area), the middle of the map (no base), our side (tiles 100-127).
    const Position enemyMain{384, 368}, enemyNatural{1600, 400}, naturalFar{1900, 1200}, ourMain{3584, 3568}, ourNatural{3264, 3568};
    bwem.areas = {
        {0, 0, 39, 39, {{enemyMain}}},
        {40, 0, 59, 39, {{naturalFar}, {enemyNatural}}},
        {100, 0, 127, 127, {{ourMain}, {ourNatural}}},
        {60, 0, 99, 127, {}},
    };

    // --- Our bases: a lost base leaves our list. ---
    const Position mainSpot{3520, 3520}, naturalSpot{3200, 3520}, emptySpot{320, 320};
    allBasePositions = {emptySpot, mainSpot, naturalSpot};
    game.See(0, 0, 127, 127);
    auto mainHatchery = Add(100, &game.us, ourMain, true, 4, 3);
    auto naturalHatchery = Add(101, &game.us, ourNatural, true, 4, 3);
    Add(102, &game.them, enemyMain, true, 4, 3); // An enemy depot is not one of our bases.
    BasesTools::SetOurBasePosition();
    Check(BasesTools::GetAllOurBasePositions() == std::vector<Position>{mainSpot, naturalSpot}, "both our bases listed");
    naturalHatchery->alive = false;
    BasesTools::SetOurBasePosition();
    Check(BasesTools::GetAllOurBasePositions() == std::vector<Position>{mainSpot}, "our lost natural leaves the list");
    Check(Logged("our_base_lost", "3200,3520"), "the lost base is logged");
    naturalHatchery->alive = true;
    BasesTools::SetOurBasePosition();
    Check(BasesTools::GetAllOurBasePositions() == std::vector<Position>{mainSpot, naturalSpot}, "a base taken again is listed again");
    mainHatchery->alive = false;
    BasesTools::SetOurBasePosition();
    Check(BasesTools::GetAllOurBasePositions() == std::vector<Position>{naturalSpot}, "losing the main keeps the natural");
    game.units.clear();
    game.visible.clear();

    // --- Enemy bases. Nothing known yet: the army scouts. ---
    Check(BasesTools::GetEnemyBasePosition() == Positions::None, "no enemy base known at the start");

    // The enemy main is seen: a Pylon first, then the Nexus and a Gateway. (Since September 2026 the
    // first building seen was the target: here the Pylon.)
    game.See(0, 0, 59, 39);
    auto pylon = Add(1, &game.them, {500, 600});
    auto nexus = Add(2, &game.them, enemyMain, true, 4, 3);
    auto gateway = Add(3, &game.them, {700, 500}, false, 4, 3);
    for (auto unit : {pylon, nexus, gateway}) BasesTools::RememberEnemyBuilding(unit);
    BasesTools::VerifyEnemyBases();
    Check(BasesTools::GetAllEnemyBasePositions() == std::vector<Position>{enemyMain}, "main buildings credited to the main base");
    Check(BasesTools::GetEnemyBasePosition() == enemyMain, "the army goes for the main's Nexus, not the first Pylon seen");
    Check(Logged("enemy_base_added", "384,368"), "the new enemy base is logged");

    // Natural: Nexus off its usual spot, a Photon Cannon beside it. Credited to the nearest base in their
    // area, though the area lists a farther base first. (The May 2025 code took the first base within
    // 1280 px in BWEM's order, so a building could be credited to a base it wasn't at.)
    auto naturalNexus = Add(4, &game.them, {1700, 450}, true, 4, 3);
    auto cannon = Add(5, &game.them, {1800, 600});
    BasesTools::RememberEnemyBuilding(naturalNexus);
    BasesTools::RememberEnemyBuilding(cannon);
    // A proxy Gateway in the middle of the map, where there is no base.
    auto proxy = Add(6, &game.them, {2400, 2400}, false, 4, 3);
    game.See(70, 70, 80, 80);
    BasesTools::RememberEnemyBuilding(proxy);
    BasesTools::VerifyEnemyBases();
    Check(BasesTools::GetAllEnemyBasePositions() == std::vector<Position>{enemyMain, enemyNatural, Position{2400, 2400}},
          "natural credited to its nearest base, the proxy kept at its own position");
    Check(BasesTools::GetEnemyBasePosition() == enemyMain, "the first known base stays the target");

    // Buildings out of sight are assumed to stand.
    game.visible.clear();
    BasesTools::VerifyEnemyBases();
    Check(BasesTools::GetAllEnemyBasePositions().size() == 3, "bases in the fog are kept");

    // --- A destroyed enemy base is dropped. ---
    game.See(0, 0, 39, 39);
    nexus->alive = false;
    BasesTools::ForgetEnemyBuilding(nexus); // onUnitDestroy
    BasesTools::VerifyEnemyBases();
    Check(Listed(enemyMain), "the main stands while its Pylon and Gateway do");
    Check(BasesTools::GetEnemyBasePosition() == Position{500, 600}, "then the army goes for its building nearest the centre");
    // The Pylon dies out of sight (nobody saw it go): kept until its tile is seen without it.
    game.visible.clear();
    pylon->alive = false;
    BasesTools::VerifyEnemyBases();
    Check(BasesTools::GetEnemyBasePosition() == Position{500, 600}, "a building gone in the fog is kept until seen gone");
    game.See(0, 0, 39, 39);
    gateway->alive = false;
    BasesTools::VerifyEnemyBases(); // Both gone in one pass: nothing is skipped while the list shrinks.
    Check(!Listed(enemyMain), "a base whose buildings were all killed is dropped");
    Check(Logged("enemy_base_dropped", "384,368"), "the dropped base is logged");
    Check(BasesTools::GetEnemyBasePosition() == Position{1700, 450}, "the army moves on to the next known base");

    // --- A live enemy base whose buildings sit off the stored tile is kept. ---
    game.See(40, 0, 59, 39);
    naturalNexus->alive = false;
    BasesTools::ForgetEnemyBuilding(naturalNexus);
    BasesTools::VerifyEnemyBases();
    bool enemyOnStoredTile = false;
    for (auto unit : game.getUnitsOnTile(TilePosition(enemyNatural))) enemyOnStoredTile = enemyOnStoredTile || unit->player == &game.them;
    Check(game.isVisible(TilePosition(enemyNatural)) && !enemyOnStoredTile, "the natural's stored tile is in sight and empty");
    Check(Listed(enemyNatural), "the natural is kept: its Cannon stands off the stored tile");
    Check(BasesTools::GetEnemyBasePosition() == Position{1800, 600}, "the army goes for the Cannon");

    // A refinery killed turns back into a neutral geyser: forgotten, not kept as an enemy building.
    auto refinery = Add(7, &game.them, {1500, 900}, false, 4, 2);
    BasesTools::RememberEnemyBuilding(refinery);
    refinery->player = &game.nobody;
    BasesTools::VerifyEnemyBases();
    Check(!enemyBases.Knows(7), "a refinery turned geyser is forgotten");

    // A Command Center that lifts off and lands at the natural moves with it.
    auto commandCenter = Add(8, &game.them, {200, 900}, true, 4, 3);
    game.See(0, 0, 59, 39);
    BasesTools::RememberEnemyBuilding(commandCenter);
    BasesTools::VerifyEnemyBases();
    Check(Listed(enemyMain), "a Command Center seen in the main lists the main again");
    commandCenter->position = enemyNatural; // Lands on the natural's own spot.
    BasesTools::VerifyEnemyBases();
    Check(!Listed(enemyMain) && enemyBases.BaseOfBuilding(8) == enemyNatural, "a building that flew to the natural counts there");

    // A Command Center we infested is ours: forgotten (Adaptive's onUnitRenegade, and the frame check),
    // but the base it stood on stays known while the Cannon stands.
    commandCenter->player = &game.us;
    BasesTools::RemoveEnemyBasePosition(commandCenter->position);
    Check(!enemyBases.Knows(8), "an infested Command Center is no longer an enemy building");
    Check(Listed(enemyNatural) && BasesTools::GetEnemyBasePosition() == Position{1800, 600},
          "the base of an infested Command Center stays known by its other buildings");
    auto infested = Add(9, &game.them, {1500, 300});
    BasesTools::RememberEnemyBuilding(infested);
    infested->player = &game.us;
    BasesTools::VerifyEnemyBases();
    Check(!enemyBases.Knows(9), "a building that turned ours is forgotten by the frame check too");

    // The proxy is killed where we see it; then the Cannon: no enemy base left, the army scouts again.
    proxy->alive = false;
    BasesTools::ForgetEnemyBuilding(proxy);
    cannon->alive = false;
    BasesTools::VerifyEnemyBases();
    Check(BasesTools::GetAllEnemyBasePositions().empty(), "every enemy base dropped once all their buildings are gone");
    Check(BasesTools::GetEnemyBasePosition() == Positions::None, "no target left");

    // --- The pure rules on their own. ---
    Check(BaseLists::BaseOf(Position{100, 100}, std::vector<Position>{}) == Position{100, 100}, "no base in the area: the building itself");
    Check(BaseLists::KeepOurBases(std::vector<Position>{{1, 1}, {2, 2}, {3, 3}}, std::vector<Position>{{3, 3}, {4, 4}, {1, 1}}) ==
          std::vector<Position>({{1, 1}, {3, 3}, {4, 4}}), "kept bases keep their order, new ones go last");

    if (failures) return 1;
    std::cout << "Base list regressions passed.\n";
}
'''

with tempfile.TemporaryDirectory(prefix='ikkrius-bases-') as directory:
    directory = Path(directory)
    (directory / 'bases.cpp').write_text(source)
    subprocess.run(['cl', '/nologo', '/EHsc', '/std:c++20', '/W4', '/WX', f'/I{ROOT / "visualstudio"}',
                    'bases.cpp', '/Fe:bases.exe'], cwd=directory, check=True)
    subprocess.run([str(directory / 'bases.exe')], check=True)
