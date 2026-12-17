from pathlib import Path
from typing import Iterator
from PIL import ImageColor
from src.Parsers.map_parser import MapParser
from src.Parsers.parse_rules import Zones
from .drone_utils import Drone
from src.drone_brain.graph import Graph
from src.drone_brain.dijkstra import dijkstra, path_maker


def _drone_constructor(
    num_drones: int, path: list[str]
) -> list[Drone]:
    """creates drone objects with path and start hub"""

    if not path:
        raise ValueError("No path from start to end found")

    start = path[0]
    drones: list[Drone] = []

    for i in range(num_drones):
        drone = Drone(
            name=f"D{i + 1}",
            current_hub=start,
            path=path.copy()
        )
        drones.append(drone)

    return drones


def drone_trafficing(map_path: Path) -> None:
    """Run all turns immediately for the terminal."""

    for _ in simulation_turns(MapParser(map_path)):
        pass


def simulation_turns(parser: MapParser) -> Iterator[list[Drone]]:
    """Yield each turn's moving drones before updating their positions."""

    graph = Graph(parser)
    start_hub = parser.start_hub
    end_hub = parser.end_hub
    drone_count = parser.num

    # check this cuz their type in MapParser also allows None or type
    if start_hub is None or end_hub is None or drone_count is None:
        raise ValueError("Missing start, end, or drone count")

    start = start_hub.name
    end = end_hub.name
    totalCost_sofar, next_hop = dijkstra(graph, end)
    path = path_maker(start, end, next_hop)

    drones = _drone_constructor(drone_count.num, path)

    # how many drones inside each hub
    hub_occupied: dict[str, int] = {name: 0 for name in parser.hubs}
    hub_occupied[start] = drone_count.num

    # how many dornes inside each link
    link_occupied: dict[frozenset[str], int] = {}

    for c in parser.connections.values():
        link_occupied[frozenset((c.a, c.b))] = 0

    # Reserved for drones travelling to restricted hubs
    hub_reserved: dict[str, int] = {name: 0 for name in parser.hubs}

    def plan_movements() -> tuple[list[Drone], dict[str, int], dict[str, int]]:
        """ Plan and queue feasible drone movements for the current turn """

        # def find_alternative_hub(drone: Drone) -> str | None:
        #     """ Drones don't have to wait
        #     they find alternative neighbour hubs """

        #     current = drone.current_hub
        #     for n in graph.neighbours[current]:
        #         alter_occupied = (  # check alternative neighbour hubs
        #             planned_hub_occupied[n]
        #             + planned_hub_reserved[n]
        #         )
        #         edge = frozenset((current, n))

        #         if parser.hubs[n].zone == Zones.BLOCKED:
        #             continue
        #         if n != end and alter_occupied >= parser.hubs[n].max_drone_capacity:
        #             continue
        #         if (
        #             link_occupied[edge]
        #             >= parser.connections[edge].max_link_capacity
        #         ):
        #             continue
        #         if totalCost_sofar[n] > totalCost_sofar[current]:
        #             continue
        #         if totalCost_sofar[n] == totalCost_sofar[current]:
        #             visited = drone.path[:drone.path.index(current) + 1]
        #             route = path_maker(n, end, next_hop)
        #             if set(visited).intersection(route):
        #                 continue
        #         return n
        #     return None

        link_occupied.update({edge: 0 for edge in link_occupied})

        planned_hub_occupied = hub_occupied.copy()
        planned_hub_reserved = hub_reserved.copy()
        queued_movements: list[Drone] = []

        # First: drones already on restricted connections
        # must arrive this turn.
        for drone in drones:
            if not drone.in_restricted:
                continue

            next_hub = drone.next_hub
            if next_hub is None:
                continue

            current = drone.current_hub
            edge = frozenset((current, next_hub))

            link_occupied[edge] += 1
            planned_hub_reserved[next_hub] -= 1
            planned_hub_occupied[next_hub] += 1
            queued_movements.append(drone)

        # Second: plan new movements, closest to goal first.
        ordered_drones = sorted(
            drones,
            key=lambda d: totalCost_sofar[d.current_hub]
        )

        for drone in ordered_drones:
            if drone.in_restricted:
                continue

            current = drone.current_hub
            next_hub = drone.next_hub

            if next_hub is None:
                continue

            if parser.hubs[next_hub].zone == Zones.BLOCKED:
                continue

            edge = frozenset((current, next_hub))
            # alter_hub = None

            if next_hub != end:
                total_hub_occupied = (  # drone's intended next hub
                    planned_hub_occupied[next_hub]
                    + planned_hub_reserved[next_hub]
                )

                hub_full = (
                    total_hub_occupied
                    >= parser.hubs[next_hub].max_drone_capacity
                )

                link_full = (
                    link_occupied[edge]
                    >= parser.connections[edge].max_link_capacity
                )

                if hub_full or link_full:
                    # alter_hub = find_alternative_hub(drone)

                    # if alter_hub is None:
                    continue

                    # next_hub = alter_hub
                    # alter_position = drone.path.index(current)
                    # alter_path = path_maker(next_hub, end, next_hop)
                    # new_path = drone.path[:alter_position + 1] + alter_path
                    # drone.path = new_path

            # edge = frozenset((current, next_hub))

            if (
                link_occupied[edge]
                >= parser.connections[edge].max_link_capacity
            ):
                continue

            planned_hub_occupied[current] -= 1

            if parser.hubs[next_hub].zone == Zones.RESTRICTED:
                # Reserve destination space for next turn.
                planned_hub_reserved[next_hub] += 1
            else:
                planned_hub_occupied[next_hub] += 1

            link_occupied[edge] += 1
            queued_movements.append(drone)

        for hub in planned_hub_occupied:
            if hub in (start, end):
                continue
            total_hub_occupied = (
                planned_hub_occupied[hub] + planned_hub_reserved[hub]
            )
            if not (
                0 <= total_hub_occupied
                <= parser.hubs[hub].max_drone_capacity
            ):
                raise AssertionError(
                    f"Invalid occupancy at hub '{hub}': "
                    f"{total_hub_occupied} drones, "
                    f"capacity: {parser.hubs[hub].max_drone_capacity}"
                    )

        return (
            queued_movements,
            planned_hub_occupied,
            planned_hub_reserved
        )

    def print_movement(text: str, hub: str) -> None:
        """ Print a movement in the destination hub's color """

        color = parser.hubs[hub].color

        try:
            rgb = ImageColor.getrgb(color or "white")
            r, g, b = rgb[0], rgb[1], rgb[2]
        except ValueError:
            r, g, b = 255, 255, 255
        # some weird ANSI stuff to print colored texts idk
        print(f"\033[38;2;{r};{g};{b}m{text}\033[0m", end=" ")

    def execute_movements(
        queued_movements: list[Drone],
        planned_hub_occupied: dict[str, int],
        planned_hub_reserved: dict[str, int]
    ) -> None:
        """ Apply planned movements,
        update drone and hub state,
        print the turn """

        for drone in queued_movements:
            next_hub = drone.next_hub

            if next_hub is None:
                continue

            if drone.in_restricted:
                # Second turn: arrive at restricted hub.
                drone.current_hub = next_hub
                drone.in_restricted = False
                print_movement(
                    f"{drone.name}-{next_hub}",
                    next_hub
                )

            elif parser.hubs[next_hub].zone == Zones.RESTRICTED:
                # First turn: enter the connection.
                drone.in_restricted = True
                print_movement(
                    f"{drone.name}-{drone.current_hub}-{next_hub}",
                    next_hub
                )

            else:
                drone.current_hub = next_hub
                print_movement(
                    f"{drone.name}-{next_hub}",
                    next_hub
                )

        print()

        hub_occupied.update(planned_hub_occupied)
        hub_reserved.update(planned_hub_reserved)

    turn = 0
    while not all(drone.current_hub == end for drone in drones):
        # while not all drones are at the end!
        # while any (balh != end for blah)
        # while u still found any drones that arent' at the end
        (
            queued_movements,
            planned_hub_occupied,
            planned_hub_reserved
        ) = plan_movements()

        if not queued_movements:
            raise RuntimeError("No drones can move")

        # The GUI resumes this loop when the turn's animation finishes
        yield queued_movements

        execute_movements(
            queued_movements,
            planned_hub_occupied,
            planned_hub_reserved
        )
        turn += 1

    print(f"\nTotal turns: {turn}")
