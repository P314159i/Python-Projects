from .graph import Graph
from src.Parsers.parse_rules import Zones

class Dijkstra:
    """ Path can only be understood backwards...(Pierkegaard) """
        
    def __init__(self, graph: Graph)  ->  None:

        self.totalCost_sofar: dict[str, int | float] = {}
        self.unvisited: set[str] = set(graph.neighbours.keys())
        self.next_hops: dict[str, str] = {}
        self.target = graph.end_hub
        self.start = graph.start_

    def dijkstra() -> ?:
        
        if sel.target not in graph.neighbours:
            raise ValueError(
                f"Wait... there is no '{sel.target}' target hub to go to!"
            )
        for node in graph.neighbours:
            totalCost_sofar[node] = float("inf")

        totalCost_sofar[sel.target] = 0

        while unvisited:
            current = min(
                unvisited,
                key=lambda unvis: (totalCost_sofar[unvis], unvis)
            )
            unvisited.remove(current)

            if totalCost_sofar[current] == float("inf"):
                break

            for neighbour in graph.neighbours[current]:
                if neighbour not in unvisited:
                    continue

                new_totalCost_sofar = (  # from target to start backwards
                    totalCost_sofar[current]  # acuumulted from current to trget
                    + graph.neighbours[neighbour][current]
                )  # cost from neighbour to target through current (N->C->T)

                if new_totalCost_sofar == totalCost_sofar[neighbour]:
                    if graph.hubs[current].zone == Zones.PRIORITY:
                        next_hop[neighbour] = current
                elif new_totalCost_sofar < totalCost_sofar[neighbour]:
                    totalCost_sofar[neighbour] = new_totalCost_sofar
                    next_hop[neighbour] = current  # next best step for EVERY hub

        return totalCost_sofar, next_hop

    def path_maker(self.start: str, sel.target: str, next_hop: dict[str, str]) -> list[str]:
        """
        Its my matrix's keymaker!

        Build a path from the start hub to the sel.target using next hops.
        Return an empty list if no path exists.
        """

        path: list[str] = [start]
        current = start

        while current != sel.target:
            if current not in next_hop:
                return []  # No path exists
            current = next_hop[current]
            path.append(current)

        return path

    # Original routing code from drone_traffic.py

    # totalCost_sofar, next_hop = dijkstra(graph, end)
    # path = path_maker(start, end, next_hop)

    # def find_alternative_hub(drone: Drone) -> str | None:
    #     """ Drones don't have to wait
    #     they find alternative neighbour hubs """
    #
    #     current = drone.current_hub
    #     for n in graph.neighbours[current]:
    #         alter_occupied = (
    #             planned_hub_occupied[n]
    #             + planned_hub_reserved[n]
    #         )
    #         edge = frozenset((current, n))
    #
    #         if parser.hubs[n].zone == Zones.BLOCKED:
    #             continue
    #         if (
    #             n != end
    #             and alter_occupied >= parser.hubs[n].max_drone_capacity
    #         ):
    #             continue
    #         if (
    #             link_occupied[edge]
    #             >= parser.connections[edge].max_link_capacity
    #         ):
    #             continue
    #         if totalCost_sofar[n] >= totalCost_sofar[current]:
    #             continue
    #         if totalCost_sofar[n] == totalCost_sofar[current]:
    #             visited = drone.path[:drone.path.index(current) + 1]
    #             route = path_maker(n, end, next_hop)
    #             if set(visited).intersection(route):
    #                 continue
    #         return n
    #     return None

    # alter_hub = find_alternative_hub(drone)
    # if alter_hub is None:
    #     continue
    # next_hub = alter_hub
    # alter_position = drone.path.index(current)
    # alter_path = path_maker(next_hub, end, next_hop)
    # new_path = drone.path[:alter_position + 1] + alter_path
    # drone.path = new_path
