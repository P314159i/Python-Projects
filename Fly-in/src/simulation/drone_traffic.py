
from pathlib import Path

from src.Parsers.map_parser import MapParser
from src.Parsers.parse_rules import Zones
from .simul_rules import Drone
from src.drone_brain.graph import Graph
from src.drone_brain.dijkstra import dijkstra, path_maker


def _drone_constructor(
    num_drones: int, start: str, path: list[str]
) -> list[Drone]:

    if not path:
        raise ValueError("No path from start to end found")

    drones: list[Drone] = []

    for i in range(num_drones):
        drone = Drone(
            name=f"drone_{i}",
            current_hub=start,
            path=path.copy()
        )
        drones.append(drone)

    return drones


def drone_trafficing(map_path: Path) -> None:

    parser = MapParser(map_path)
    parser.parse()

    graph = Graph(parser)
    start = parser.start_hub.name
    end = parser.end_hub.name

    _, next_hop = dijkstra(graph, end)
    path = path_maker(start, end, next_hop)

    drones = _drone_constructor(parser.num.num, start, path)

    # how many drones inside each hub
    hub_occupied: dict[str, int] = {name: 0 for name in parser.hubs}
    hub_occupied[start] = parser.num.num

    # how many dornes inside each link
    link_occupied: dict[frozenset[str], int] = {}

    for c in parser.connections.values():
        link_occupied[frozenset((c.a, c.b))] = 0

    # Reserved for drones travelling to restricted hubs
    hub_reserved: dict[str, int] = {name: 0 for name in parser.hubs}

    def plan_movements() -> tuple[
        list[Drone], dict[str, int], dict[str, int]
    ]:

        link_occupied.update({edge: 0 for edge in link_occupied})

        planned_hub_occupied = hub_occupied.copy()
        planned_hub_reserved = hub_reserved.copy()
        queued_movements: list[Drone] = []

        # First: drones already on restricted connections
        # must arrive this turn.
        for drone in drones:
            if not drone.in_restricted:
                continue # so skipps all initial state where al drones are in start, ebgins from 2nd round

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
            key=lambda d: d.path.index(d.current_hub),
            reverse=True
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

            if next_hub != end:
                total_hub_occupied = (
                    planned_hub_occupied[next_hub]
                    + planned_hub_reserved[next_hub]
                )

                if total_hub_occupied >= parser.hubs[next_hub].max_drone_capacity:
                    continue

            if (link_occupied[edge]>= parser.connections[edge].max_link_capacity):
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
            total_hub_occupied = planned_hub_occupied[hub] + planned_hub_reserved[hub]
            if not (0 <= total_hub_occupied <= parser.hubs[hub].max_drone_capacity):
                raise AssertionError

        return (
            queued_movements,
            planned_hub_occupied,
            planned_hub_reserved
        )

    def execute_movements(
        queued_movements: list[Drone],
        planned_hub_occupied: dict[str, int],
        planned_hub_reserved: dict[str, int]
    ) -> None:

        for drone in queued_movements:
            next_hub = drone.next_hub

            if next_hub is None:
                continue

            if drone.in_restricted:
                # Second turn: arrive at restricted hub.
                drone.current_hub = next_hub
                drone.in_restricted = False

            elif parser.hubs[next_hub].zone == Zones.RESTRICTED:
                # First turn: enter the connection.
                drone.in_restricted = True

            else:
                drone.current_hub = next_hub

        hub_occupied.update(planned_hub_occupied)
        hub_reserved.update(planned_hub_reserved)

    turn = 0
    while not all(drone.current_hub == end for drone in drones):

        queued_movements, planned_hub_occupied, planned_hub_reserved = (
            plan_movements()
        )

        if not queued_movements:
            raise RuntimeError("No drones can move")

        execute_movements(
            queued_movements,
            planned_hub_occupied,
            planned_hub_reserved
        )
        turn += 1

        for drone in drones:
            print(turn, drone.name, drone.current_hub, drone.in_restricted)




if __name__ == "__main__":
    drone_trafficing(
        Path(
            "//home/pidi/Documents/My github repos/Python-42-school/Fly-in/maps/medium/02_circular_loop.txt"
        )
    )
