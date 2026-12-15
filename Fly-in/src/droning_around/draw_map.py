import graphviz
from src.Parsers.map_parser import MapParser
from src.Parsers.parse_rules import Zones
from PySide6.QtWidgets import (
    QGraphicsView, QGraphicsScene, QGraphicsPixmapItem, QMessageBox
)
from PySide6.QtGui import QPen, QColor, QBrush, QPainter, QPainterPath, QPixmap
from PySide6.QtGui import QFont, QKeySequence, QShortcut
from PySide6.QtCore import QVariantAnimation
from .drone_traffic import simulation_turns
from .drone_utils import Drone


class MapGraph(QGraphicsView):
    """Represent the parsed map as a graphical network."""

    HUB_SIZE = 31
    SCALE = 48

    def __init__(self, parser: MapParser) -> None:
        super().__init__()

        self.parser = parser
        self.hubs = parser.hubs
        self.hub_names = list(self.hubs)
        self.positions: dict[str, tuple[float, float]] = {}
        self.paths: dict[tuple[str, str], QPainterPath] = {}
        self.drone_items: dict[str, QGraphicsPixmapItem] = {}
        start = self.parser.start_hub
        count = self.parser.num
        self.graph = graphviz.Graph(engine="dot")
        self.build_graph()
        # pipe is in bytes decode turns it into str
        self.layout_data = self.graph.pipe(format="plain").decode()
        self.scene_map = QGraphicsScene(self)  # base window view graph canvas
        self.setScene(self.scene_map)  # canvas contain graph drawing
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setStyleSheet("background: transparent; border: none;")
        pen = QPen(QColor("#8de0bc"))
        pen.setWidth(3)
        brush = QBrush(QColor("#103442"))
        width = self.HUB_SIZE * 1.75
        height = self.HUB_SIZE
        edges: list[list[str]] = []
        icon = QPixmap("dd.png").scaled(30, 30)

        labels = self.scene_map.createItemGroup([])
        self.name_shortcut = QShortcut(QKeySequence("N"), self)
        self.name_shortcut.activated.connect(
            lambda: labels.setVisible(not labels.isVisible())
        )

        for line in self.layout_data.splitlines():
            parts = line.split()
            if parts[0] == "node":
                x, y = self._scene_point(parts[2], parts[3])
                self.scene_map.addEllipse(
                    x - width / 2, y - height / 2,
                    width, height, pen, brush
                )
                name = self.hub_names[int(parts[1])]
                self.positions[name] = (x, y)
                label = self.scene_map.addSimpleText(name, QFont("Orbitron", 7))
                label.setBrush(QBrush(pen.color()))
                label.setPos(
                    x - label.boundingRect().width() / 2,
                    y + height / 2 + 3
                )
                labels.addToGroup(label)

            elif parts[0] == "edge":
                edges.append(parts)

        for edge in edges:
            self._draw_connection(edge, pen)

        if start is not None and count is not None:
            x, y = self.positions[start.name]

            for i in range(count.num):
                drone = self.scene_map.addPixmap(icon)
                drone.setOffset(-15, -15)
                drone.setPos(x, y)
                drone.setZValue(2)
                self.drone_items[f"D{i + 1}"] = drone

        self.turns = simulation_turns(parser)
        self.moving: list[Drone] = []
        self.anim = QVariantAnimation(self)
        self.anim.setDuration(400)
        self.anim.setStartValue(0.0)
        self.anim.setEndValue(1.0)
        self.anim.valueChanged.connect(self._move_drones)
        self.anim.finished.connect(self._next_turn)
        self._next_turn()

    def _next_turn(self) -> None:
        """Resume the simulation and animate the next group of moves."""
        try:
            self.moving = next(self.turns, [])
        except (ValueError, RuntimeError, AssertionError) as error:
            QMessageBox.critical(self, "Simulation error", str(error))
            return

        if self.moving:
            self.anim.start()

    def _move_drones(self, progress: float) -> None:
        """Move all active drones along their curves for this frame."""
        for drone in self.moving:
            end = drone.next_hub
            if end is None:
                continue

            path = self.paths[drone.current_hub, end]
            fraction = progress
            # Restricted moves use half the connection per turn.
            if drone.in_restricted:
                fraction = (1 + progress) / 2
            elif self.hubs[end].zone == Zones.RESTRICTED:
                fraction = progress / 2

            percent = path.percentAtLength(path.length() * fraction)
            self.drone_items[drone.name].setPos(path.pointAtPercent(percent))

    def _scene_point(self, x: str, y: str) -> tuple[float, float]:
        """Scale Graphviz coordinates and flip the vertical axis for Qt."""
        return float(x) * self.SCALE * 1.04, -float(y) * self.SCALE * 1.2

    def _draw_connection(self, edge: list[str], pen: QPen) -> None:
        """Draw the Graphviz curve behind the two connected hubs."""
        start = self.hub_names[int(edge[1])]
        end = self.hub_names[int(edge[2])]
        count = int(edge[3])
        points = [
            self._scene_point(edge[i], edge[i + 1])
            for i in range(4, 4 + 2 * count, 2)
        ]

        # Graphviz ends its curves at the borders of its own node shapes.
        path = QPainterPath()
        path.moveTo(*self.positions[start])
        path.lineTo(*points[0])
        # Each cubic segment uses two control points and an endpoint.
        for i in range(1, count, 3):
            path.cubicTo(*points[i], *points[i + 1], *points[i + 2])
        path.lineTo(*self.positions[end])
        self.paths[(start, end)] = path
        self.paths[(end, start)] = path.toReversed()
        self.scene_map.addPath(path, pen).setZValue(-1)

    def build_graph(self) -> None:
        """Lay out hubs and route their connections with Graphviz."""

        self.graph.attr("node", shape="circle", fixedsize="true", width="1.5")
        self.graph.attr(rankdir="LR", nodesep="0.5", ranksep="0.7")

        # Numeric IDs keep punctuation in hub names out of Graphviz syntax.
        ids = {name: str(i) for i, name in enumerate(self.hub_names)}
        for node_id in ids.values():
            self.graph.node(node_id, label="")

        for connection in self.parser.connections.values():
            self.graph.edge(ids[connection.a], ids[connection.b])
