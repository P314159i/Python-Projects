import sys
import glob
from pathlib import Path
from src.droning_around import handle_map
from src.simulation.drone_traffic import drone_trafficing


if __name__ == "__main__":

    folders = [p for p in Path("maps").rglob("*") if p.is_dir()]
    difficulty = input(f"Hit me! How difficult? [easy], [medium], [hard], [challender]: ")
    for f in folders:
        if difficulty == f.name:
            print(f"\nᯓ★{str(difficulty).upper()}!\n")
            break
    else:
        print("\n...try again, you dyslexic.\n")
        sys.exit(0)
    
    for f in folders:
        maps = [m for m in f.glob("*.txt")]
        map = input(f"Choose a map: {[m.name.strip('.txt') for m in maps]}: ")
        for m in maps:
            if map in m.name.strip('.txt'):
                path = Path(map)
                break
    print(path)



# # Linear path: A single route.
# # Fork: A route splitting into multiple branches.
# # Bottleneck: A narrow passage with limited capacity.
# # Dead end: A route that leads nowhere.
# # Circular loop: A route containing a cycle.
# # Maze: Multiple interconnected routes.
# # Priority puzzle: Routes involving preferred hubs.
# # deadlck


# main.py
# └── calls drone_trafficing()
#     └── src/simulation/drone_traffic.py
#         ├── reads and validates the map
#         │   └── src/Parsers/map_parser.py
#         │       └── src/Parsers/parse_rules.py  (map data types and validation)
#         ├── builds the map graph
#         │   └── src/drone_brain/graph.py
#         ├── finds routes
#         │   └── src/drone_brain/dijkstra.py
#         └── creates and moves drones
#             └── src/simulation/simul_rules.py

# src/droning_around/handle_map.py
# └── src/droning_around/map_utils.py
#     ├── uses src/Parsers/map_parser.py
#     └── src/droning_around/drone_around.py
#         └── src/droning_around/draw_map.py