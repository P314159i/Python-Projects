import graphviz
from src.Parsers.map_parser import MapParser
from PySide6.QtWidgets import QWidget


class MapGraph(QWidget):
    """Represent the parsed map as a graphical network."""

    def __init__(self, parser: MapParser) -> None:
        super().__init__()
        self.parser = parser
        self.graph = graphviz.Graph(engine="dot")
        self.build_graph()

    def build_graph(self) -> None:

        self.graph.attr("node", shape="circle", fixedsize="true", width="1.5")
        self.graph.attr(rankdir="LR", nodesep="0.5", ranksep="0.7")

        for hub in self.parser.hubs:
            self.graph.node(hub)

        for connection in self.parser.connections.values():
            self.graph.edge(connection.a, connection.b)
