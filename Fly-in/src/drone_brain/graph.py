from src.Parsers.map_parser import MapParser
from src.Parsers.parse_rules import Hubs, Connection, Zones

class Graph:
    """Represents the map as a weighted adjacency list."""

    def __init__(self, parser: MapParser) -> None:
        """Build the graph and neighbours with parsed data.
        Assigns movement costs based on destination hub zones
        and excludes connections involving blocked hubs."""

        self.hubs: dict[str, Hubs] = parser.hubs
        self.connections: dict[frozenset[str], Connection] = parser.connections # {b-a} == {a, b}: thier Conneciton
        self.neighbours: dict[str, dict[str, int]] = {} # con.a con.b cost[a->b] based on b's cost
        self.cost: dict[Zones, int] = {
            Zones.NORMAL: 1,
            Zones.RESTRICTED: 2,
            Zones.PRIORITY: 1
        }
        for hub in self.hubs:
            self.neighbours[hub] = {} # avoids KeyError later cuz [x][y] = z , searches for x to initialize y and z

        for con in self.connections.values(): # can be a-b and a-c but not a-b and b-a
            if self.hubs[con.b].zone != Zones.BLOCKED and self.hubs[con.a].zone != Zones.BLOCKED:
                self.neighbours[con.a][con.b] = self.cost[self.hubs[con.b].zone]
                self.neighbours[con.b][con.a] = self.cost[self.hubs[con.a].zone]
