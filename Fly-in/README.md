*This project has been created as part of the 42 curriculum by pidi*

# [Description] Pi drones In a Nutshell!

```text
src/
├── __init__.py
├── Parsers/                  # Map parsing and validation
│   ├── __init__.py
│   ├── map_parser.py         # Reads and validates the selected map
│   └── parse_rules.py        # Defines hubs, zone types, connections and drone counts
├── drone_brain/              # Graph construction and pathfinding
│   ├── __init__.py
│   ├── graph.py              # Builds the weighted adjacency list
│   └── dijkstra.py           # Finds routes using reverse Dijkstra
└── droning_around/           # Movement simulation and visualization
    ├── __init__.py
    ├── drone_utils.py        # Defines the Drone model
    ├── drone_traffic.py      # Plans and executes each turn
    ├── handle_map.py         # Manages the menu and map pages
    ├── map_utils.py          # Lists maps and handles parsing errors in the GUI
    └── draw_map.py           # Draws the network and animates the drones
```


    . Parsing reads all maps through class MapParser in map_parser.py, validates parsed data, and stored in attributes.
        Class MapParser can be instantiated and used for any map (duh).
        File parser_rules.py consists of Pydantic models for hubs, different hub zones, hub connections, and number of hubs,
        to easily define and apply rules (Fields) on the attributes. Although now I see it as redundant validation check and
        would have used @dataclass instead, as the regex and MapParser already validate most of the inputs.

    . Algorithm is a reversed dijkstra that starts from the end hub, towards the known start hub, therefor by default I would be 
        avoiding the paths leading to dead-ends, you know?
        Graph constructs a dictionary of neighbouring hubs, along with their zone costs.

    . Simulation was the hardest part, where you are given the map data, parsed and analyzed, now ready to plan your movements.
        The Drone base model is to construct drones with features "name", "current hub" and the "shortest path". Later on,
        drones will update their current hub at each turn, and will update the path they take at each turn if they find a faster route.

        But don't get too excited yet (I did) nothing's moving here; only planning, to indicate what drones are to move and where to, at this round.
        drone_trafficing is a long function with many nested functions of planning and executing movements into queue_movements list of drones.

        When planning movements, we also have to consider other possible detours other than "the path", so that drones don't have to wait in line, in find_alternative_hub function. 

    . You can get excited here (I didn't) finally the snapshots are put into sequencial movements, in a charming visual just for you!
        The hanlde_map.py takes you to the graphical interface with main window to choose the map, and then map visulization.
        It lets you choose the difficulty level and map file you want to be shown.
        map_utils.py are the utility functions to to find the available maps from map folders, and parse_map_selected() to parse your chosen map.

        MapGraph class implements the visualization.
        The selected map is parsed in parse_map_selected(), passed to drone_move(), and then passed to MapCanvas(parser);


add these to later ons
        <!-- # {b-a} == {a, b}: connection
        self.connections: dict[frozenset[str], Connection] = parser.connections
        # con.a con.b cost[a->b] - b's cost
        self.neighbours: dict[str, dict[str, int]] = {} -->
        
<!-- # # Linear path: A single route.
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

Reverse Dijkstra calculates costs in this order:
1. d → target
2. c → d → target
3. b → c → d → target
4. a → b → c → d → target
5. start → a → b → c → d → target -->

# [Instructions]

## Glossary: Classes, variables, attributes, methods and functions, what what they do


## ** Classes and data types **

| Name        | Purpose                                                               |
| ----------- | --------------------------------------------------------------------- |
| `Path`      | Represents a filesystem path.                                         |
| `MapParser` | Reads and validates the map.                                          |
| `Zones`     | Enum representing zone types (normal, blocked, restricted, priority). |
| `Drone`     | Pydantic model storing each drone's state.                            |
| `Graph`     | Represents the map as a graph for pathfinding.                        |
| `list`      | Ordered collection of items.                                          |
| `dict`      | Collection of key-value pairs.                                        |
| `tuple`     | Ordered collection of values.                                         |
| `frozenset` | Immutable set, used as a bidirectional connection key.                |

## ** Functions **

| Function               | Purpose                                                            |
| ---------------------- | ------------------------------------------------------------------ |
| `_drone_constructor()` | Creates the drones and assigns their paths.                        |
| `drone_trafficing()`   | Initializes and runs the entire simulation.                        |
| `plan_movements()`     | Checks capacities and decides which drones can move during a turn. |
| `execute_movements()`  | Applies approved movements and updates actual occupancy.           |
| `dijkstra()`           | Calculates shortest-path routing information.                      |
| `path_maker()`         | Builds a path from the routing information.                        |

## ** Main simulation variables **

| Variable          | What it stores                                                                   |
| ----------------- | -------------------------------------------------------------------------------- |
| `map_path`        | Location of the input map file.                                                  |
| `parser`          | Parsed map information, including hubs and connections.                          |
| `graph`           | Graph constructed from the parsed map.                                           |
| `graph.neighbours`| Maps hub to its direct neighbours and the cost in turns to enter each one.       F|
| `start`           | Starting hub name.                                                               |
| `end`             | Destination hub name.                                                            |
| `totalCost_sofar' | Dictionary for each hub to its minimum remaining movement cost to the goal       |
| `next_hop`        | Routing information returned by Dijkstra.                                        |
| `path`            | Ordered list of hub names forming a route.                                       |
| `drones`          | List of all Drone objects.                                                       |
| `hub_occupied`    | Number of drones currently inside each hub.                                      |
| `link_occupied`   | Number of drones using or allocated to each connection during the current turn.  |
| `hub_reserved`    | Number of spaces reserved for incoming drones travelling toward restricted hubs. |
| `turn`            | Number of completed simulation turns.                                            |

## ** Planning variables **

These are especially important for understanding your simulation.

| Variable               | What it stores                                                                  |
| ---------------------- | ------------------------------------------------------------------------------- |
| `planned_hub_occupied` | Temporary copy of hub occupancy, modified while planning the current turn.      |
| `planned_hub_reserved` | Temporary copy of restricted-hub reservations.                                  |
| `queued_movements`     | List of drones approved to move this turn.                                      |
| `ordered_drones`       | Drones sorted by how far along their paths they are, closest to the goal first. |
| `current`              | Current hub name of the drone being checked.                                    |
| `next_hub`             | Next hub name of that drone, or `None`.                                         |
| `edge`                 | Frozenset containing the two endpoint hub names of a connection.                |
| `occupied`             | Number of occupied plus reserved spaces for a particular hub.                   |

** The distinction: **

- `hub_occupied` and `hub_reserved` represent actual simulation state.
- `planned_hub_occupied` and `planned_hub_reserved` represent proposed state.
- `queued_movements` identifies the drones whose movements will be executed.

## ** Drone and Parser attributes **

| Attribute                                    | Meaning
| -------------------------------------------- |
| `drone.name`                                 | Drone dentifier.
| `drone.current_hub`                          | Last hub reached by the drone.
| `drone.next_hub`                             | Next destination on its assigned path.
| `drone.path`                                 | Drone's assigned route.
| `drone.in_restricted`                        | `True` while travelling on a connection toward a restricted hub.
| `parser.hubs`                                | Dictionary of parsed hubs.
| `parser.connections`                         | Dictionary of parsed connections.
| `parser.num.num`                             | Number of drones specified in the map.
| `parser.hubs[hub].max_drone_capacity`        | Maximum occupancy of that hub.
| `parser.connections[edge].max_link_capacity` | Maximum simultaneous use of that connection.

## MapGraph setup and animation

`MapGraph` is the Qt view that displays the selected map. Its `__init__()` method
uses the parsed map to draw the network, place the drones and start the first turn.

| Name | Purpose |
| --- | --- |
| `self.graph` | Graphviz graph used to lay out the hubs and connections. |
| `self.layout_data` | Graphviz's text output containing hub coordinates and curve control points. |
| `self.hub_names` | Looks up the original hub name by its numeric Graphviz ID. |
| `self.scene_map` | The `QGraphicsScene` that holds the hubs, labels, connections and drone images. |
| `self.positions` | Maps each hub name to its centre `(x, y)` in the Qt scene. |
| `self.paths` | Maps each ordered pair of connected hubs to a `QPainterPath` so drones can follow the curve in either direction. |
| `self.drone_items` | Maps each drone ID, such as `D1`, to its image in the scene. |
| `self.turns` | Generator returned by `simulation_turns(parser)`. It yields the drones approved to move one turn at a time. |
| `self.moving` | List of `Drone` objects moving during the current turn. |
| `self.anim` | A `QVariantAnimation` that advances from 0 to 1 over 700 ms per turn. |
| `_move_drones()` | Updates drone positions as the animation progresses. A drone entering a restricted hub travels half the curve per turn. |
| `_next_turn()` | Requests the first turn, then requests another whenever the animation finishes. |

## ** PySide6 Components **

- `QApplication([])` — Creates the Qt application and manages its event loop.
- `QWidget()` — Creates the main window.
- `QComboBox()` — Creates dropdown menus for selecting difficulty and maps.
- `QVBoxLayout()` — Arranges widgets vertically.
- `QLabel()` — Displays text, such as the window title.
- `Qt.AlignmentFlag.AlignHCenter` — Horizontally centres widgets in the layout.
- `.currentTextChanged` — Emits a signal when the selected dropdown text changes.
- `.textActivated` — Emits a signal when the user activates a dropdown option.
- `.connect(function)` — Connects a signal to a function that runs when the signal occurs.
- `.currentText()` — Retrieves the currently selected text.

### Functions **

- `map_pick()` — Finds difficulty folders and their `.txt` map files.
- `update_maps()` — Refreshes the map dropdown when the difficulty changes.
- `on_map_selected()` — Builds the selected map's path, parses its contents, and returns a `MapParser` object.
- `handle_map_selected()` — Intended to connect map selection to pathfinding and visualization.

# [Resources]


# [Algorithm and Implementation Strategy]


# [Visual Representation]


<!-- Pi searches random:
 What you're describing is called **mind uploading**, also known as **whole brain emulation (WBE)**.

The theoretical process would involve:

1. **Scanning your brain** — mapping roughly 86 billion neurons and their connections.
2. **Digitizing your brain** — capturing memories, personality, and neural activity.
3. **Simulating your brain** — running a digital reconstruction on a powerful computer.
4. **Maintaining your digital existence** — using virtual environments, robotic bodies, and backups.

### How close are we?

- Scientists have [mapped an entire adult fruit fly brain](https://www.nih.gov/news-events/nih-research-matters/complete-wiring-map-adult-fruit-fly-brain).
- Brain-computer interfaces can [decode imagined speech](https://www.ninds.nih.gov/news-events/news/press-releases/decoding-inner-speech-brain-signals).
- Nobody has successfully uploaded a human consciousness.

### The biggest problem

Even if we perfectly copied your brain, **would you wake up inside the computer, or would a copy of you wake up believing it's you?**

One theoretical alternative is **gradual neural replacement**, where biological neurons are individually replaced with artificial equivalents while maintaining continuous consciousness. This remains entirely speculative.

If you're interested in working toward this as a programmer, study:

- Computational neuroscience
- Artificial intelligence
- Connectomics
- Neuromorphic computing
- Brain-computer interfaces
- High-performance computing

You could already start building a digital version of your personality using AI, personal memories, journals, and voice recordings. That would be a digital replica, though. Actual immortality remains an unsolved scientific problem. -->
