#pragma once
#include <algorithm>
#include <map>
#include <vector>

// The rules BasesTools keeps its base lists by. No BWAPI or BWEM here, so tests/bases_regression.py
// can check them: a Point is a pixel position (BWAPI::Position, or anything with x, y and ==).
namespace BaseLists {
    template <class Point>
    long long DistanceSquared(const Point& a, const Point& b) {
        const long long dx = a.x - b.x, dy = a.y - b.y;
        return dx * dx + dy * dy;
    }

    // Our bases: the listed ones that still have a depot of ours on their spot, in the order they were
    // listed, then the newly taken ones. A base whose Hatchery died leaves the list.
    template <class Point>
    std::vector<Point> KeepOurBases(const std::vector<Point>& listed, const std::vector<Point>& occupied) {
        std::vector<Point> kept;
        for (const auto& base : listed)
            if (std::find(occupied.begin(), occupied.end(), base) != occupied.end()) kept.push_back(base);
        for (const auto& base : occupied)
            if (std::find(kept.begin(), kept.end(), base) == kept.end()) kept.push_back(base);
        return kept;
    }

    // The base an enemy building belongs to: the nearest of the bases in its map area, or the building's
    // own position when its area has no base (a proxy out on the map).
    template <class Point>
    Point BaseOf(const Point& building, const std::vector<Point>& areaBases) {
        if (areaBases.empty()) return building;
        return *std::min_element(areaBases.begin(), areaBases.end(), [&](const Point& a, const Point& b) {
            return DistanceSquared(a, building) < DistanceSquared(b, building);
        });
    }

    // Known enemy bases, each judged by every enemy building we know of in it, not by one tile: a base
    // stays listed while any of its buildings may still stand, and leaves once all of them are known gone.
    // A building is known gone when it is destroyed, stops being the enemy's, or the tile we last saw it
    // on is in sight without it. Buildings in the fog are assumed to stand.
    template <class Point>
    class EnemyBases {
    public:
        // An enemy building seen at `at`, belonging to the base at `base`. Seeing it again somewhere else
        // moves it (Terran buildings fly). A base is listed from the first of its buildings we see.
        void See(int id, Point at, Point base) {
            buildings[id] = Building{at, base};
            if (std::find(bases.begin(), bases.end(), base) == bases.end()) bases.push_back(base);
            DropEmpty();
        }
        // The building is gone: destroyed, taken over, or turned back into a geyser.
        void Forget(int id) {
            if (buildings.erase(id)) DropEmpty();
        }
        // A remembered building we can't see now. If the tile we last saw it on is in sight, it isn't
        // there any more (destroyed in the fog, cancelled, or lifted off and flown away).
        void Unseen(int id, bool lastTileVisible) {
            if (lastTileVisible) Forget(id);
        }
        // Forgets the buildings remembered at `at` (one we took over). Their base goes only if they were
        // its last ones: a Command Center infested on its base's spot leaves the Barracks around it known.
        void ForgetAt(Point at) {
            for (auto it = buildings.begin(); it != buildings.end();) {
                if (it->second.at == at) it = buildings.erase(it);
                else ++it;
            }
            DropEmpty();
        }
        void Clear() { buildings.clear(); bases.clear(); }

        // Known enemy bases, in the order we first saw a building of each.
        const std::vector<Point>& Bases() const { return bases; }
        std::vector<int> Buildings() const {
            std::vector<int> ids;
            for (const auto& building : buildings) ids.push_back(building.first);
            return ids;
        }
        bool Knows(int id) const { return buildings.count(id) > 0; }
        Point LastSeen(int id) const { return buildings.at(id).at; }
        Point BaseOfBuilding(int id) const { return buildings.at(id).base; }

        // Where to go for the first known base: its building nearest the base's centre, which is its
        // depot while that stands. `none` when no enemy base is known.
        Point Target(Point none) const {
            if (bases.empty()) return none;
            const Point base = bases.front();
            const Building* best = nullptr;
            for (const auto& building : buildings) {
                if (!(building.second.base == base)) continue;
                if (!best || DistanceSquared(building.second.at, base) < DistanceSquared(best->at, base)) best = &building.second;
            }
            return best ? best->at : none;
        }

    private:
        struct Building { Point at, base; };
        std::map<int, Building> buildings;
        std::vector<Point> bases;

        void DropEmpty() {
            bases.erase(std::remove_if(bases.begin(), bases.end(), [this](const Point& base) {
                for (const auto& building : buildings)
                    if (building.second.base == base) return false;
                return true;
            }), bases.end());
        }
    };
}
