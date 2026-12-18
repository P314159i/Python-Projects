from .graph import Graph
from src.Parsers.parse_rules import Zones


def dijkstra(
        graph: Graph,
        target: str) -> tuple[
            dict[str, int | float],
            dict[str, str]
            ]:
    """
    Paths can only be understood backwards...(Pierkegaard)

    Calculate minimum movement costs and next hops towards the target.
    Perform Dijkstra's algorithm backwards from the target,
    preferring priority hubs when movement costs are equal.
    """

    totalCost_sofar: dict[str, int | float] = {}
    unvisited: set[str] = set(graph.neighbours.keys())
    next_hop: dict[str, str] = {}

    if target not in graph.neighbours:
        raise ValueError(
            f"Wait... there is no '{target}' target hub to go to!"
        )
    for node in graph.neighbours:
        totalCost_sofar[node] = float("inf")

    totalCost_sofar[target] = 0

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


def rank_alternatives(
    graph: Graph,
    totalCost_sofar: dict[str, int | float],
    next_hop: dict[str, str],
) -> dict[str, list[str]]:
    """Rank detours once per map by total travel cost, then priority."""
    alternatives: dict[str, list[str]] = {hub: [] for hub in graph.neighbours}

    for current, preferred in next_hop.items():
        neighbours = graph.neighbours[current]
        for neighbour in neighbours:
            if neighbour == preferred or neighbour == current:
                continue
            if totalCost_sofar[neighbour] > totalCost_sofar[current]:
                continue
            alternatives[current].append(neighbour)

        # Equal costs and zones keep the map's connection order.
        alternatives[current].sort(key=lambda n: (
            neighbours[n] + totalCost_sofar[n],
            graph.hubs[n].zone != Zones.PRIORITY,
        ))

    return alternatives


def path_maker(
        start: str,
        target: str,
        next_hop: dict[str, str]
        ) -> list[str]:
    """
    Its my matrix's keymaker!

    Build a path from the start hub to the target using next hops.
    Return an empty list if no path exists.
    """

    path: list[str] = [start]
    current = start

    while current != target:
        if current not in next_hop:
            return []  # No path exists
        current = next_hop[current]
        path.append(current)

    return path
