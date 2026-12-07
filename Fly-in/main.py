# from pathlib import Path
# from src.Parsers.map_parser import MapParser
# from src.drone_brain.graph import Graph
# from src.drone_brain.dijkstra import dijkstra, path_maker


# if __name__ == "__main__":
#     parser = MapParser(
#         Path("test.txt")
#     )
#     parser.parse()

#     assert parser.start_hub is not None
#     assert parser.end_hub is not None

#     graph = Graph(parser)

#     costs, next_hop = dijkstra(graph, parser.end_hub.name)

#     print("Costs:", costs)
#     print("Next hops:", next_hop)

#     path = path_maker(
#         parser.start_hub.name,
#         parser.end_hub.name,
#         next_hop
#     )

#     print("Path:", path)


# # Linear path: A single route.
# # Fork: A route splitting into multiple branches.
# # Bottleneck: A narrow passage with limited capacity.
# # Dead end: A route that leads nowhere.
# # Circular loop: A route containing a cycle.
# # Maze: Multiple interconnected routes.
# # Priority puzzle: Routes involving preferred hubs.
# # deadlck


from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from src.simulation.drone_traffic import drone_trafficing

cases = {
        "one-capacity-hub": """nb_drones: 2
    start_hub: s 0 0
    hub: a 1 0 [max_drones=2 zone=blocked]
    hub: b 2 0 [max_drones=2 zone=restricted]
    end_hub: e 2 0
    connection: s-a [max_link_capacity=2]
    connection: a-e [max_link_capacity=2]
    connection: s-b [max_link_capacity=2]
    connection: b-e [max_link_capacity=2]
    """
    }
with TemporaryDirectory() as tmp:
    # for name, contents in cases.items():
        path = "/home/pidi/Documents/My github repos/Python-42-school/Fly-in/maps/hard/02_capacity_hell.txt"
        # path.write_text(contents)
        output = StringIO()
        try:
            with redirect_stdout(output):
                drone_trafficing(path)
            print(f"{1}: completed; turns={len([line for line in output.getvalue().splitlines() if line.strip()])}")
            print(output.getvalue(), end="")
        except BaseException as exc:
            print(f"{1}: {type(exc).__name__}: {exc}")