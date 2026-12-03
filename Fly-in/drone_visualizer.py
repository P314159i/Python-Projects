

# from __future__ import annotations

# import argparse
# from contextlib import redirect_stdout
# from dataclasses import dataclass
# from io import StringIO
# from pathlib import Path
# import math
# import re
# import sys
# import time

# from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
# from PySide6.QtGui import QColor, QFont, QPainter, QPen
# from PySide6.QtWidgets import (
#     QApplication, QFrame, QHBoxLayout, QLabel, QMainWindow, QMessageBox,
#     QPushButton, QSlider, QVBoxLayout, QWidget,
# )


# @dataclass(frozen=True)
# class Hub:
#     x: int
#     y: int
#     color: str | None
#     zone: str = "normal"


# # Actual simple-fork map and the four turns supplied in the conversation.
# DEMO_HUBS = {
#     "start": Hub(0, 0, "green"),
#     "junction": Hub(1, 0, "yellow"),
#     "path_a": Hub(2, 1, "blue"),
#     "path_b": Hub(2, -1, "blue"),
#     "goal": Hub(3, 0, "red"),
# }
# DEMO_LINKS = [("start", "junction"), ("junction", "path_a"),
#               ("junction", "path_b"), ("path_a", "goal"), ("path_b", "goal")]
# DEMO_TRACE = """D1-junction D2-junction
# D1-path_a D2-path_b D3-junction D4-junction
# D1-goal D2-goal D3-path_a D4-path_b
# D3-goal D4-goal"""


# def load_project(map_path: Path):
#     """Use the existing project parser and simulator, not a second algorithm."""
#     from src.Parsers.map_parser import MapParser
#     from src.simulation.drone_traffic import drone_trafficing

#     parser = MapParser(map_path)
#     parser.parse()
#     hubs = {name: Hub(h.x, h.y, h.color, getattr(h.zone, "value", h.zone))
#             for name, h in parser.hubs.items()}
#     links = [(c.a, c.b) for c in parser.connections.values()]
#     output = StringIO()
#     with redirect_stdout(output):
#         drone_trafficing(map_path)
#     trace = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", output.getvalue())
#     return (hubs, links, parser.start_hub.name, parser.end_hub.name,
#             parser.num.num, trace, map_path.name)


# def make_frames(hubs, links, start, count, trace):
#     """One snapshot per printed turn; a connection is an intermediate position."""
#     states = {f"D{i}": (start,) for i in range(1, count + 1)}
#     frames = [states.copy()]
#     logs = ["All drones are at the start hub."]
#     edges = {frozenset(edge) for edge in links}
#     for line in trace.splitlines():
#         tokens = line.strip().split()
#         if not tokens or not any(re.match(r"^D\d+-", t) for t in tokens):
#             continue
#         seen = set()
#         for token in tokens:
#             parts = token.split("-")
#             drone, location = parts[0], tuple(parts[1:])
#             if drone not in states or drone in seen:
#                 raise ValueError(f"Invalid or repeated drone in turn {len(frames)}: {token}")
#             if len(location) == 1 and location[0] in hubs:
#                 pass
#             elif len(location) == 2 and frozenset(location) in edges:
#                 pass
#             else:
#                 raise ValueError(f"Unknown location: {token}")
#             seen.add(drone)
#             states[drone] = location
#         frames.append(states.copy())
#         logs.append("   ".join(tokens))
#     if len(frames) == 1:
#         raise ValueError("No movement lines found in the simulator output.")
#     return frames, logs


# def hub_color(hub: Hub) -> QColor:
#     color = QColor(hub.color or "#b3c2d5")
#     return color if color.isValid() else QColor("#b3c2d5")


# class MapView(QWidget):
#     def __init__(self, hubs, links, start, goal, frames):
#         super().__init__()
#         self.hubs, self.links = hubs, links
#         self.start, self.goal, self.frames = start, goal, frames
#         self.turn, self.progress = 0, 1.0
#         self.setMinimumSize(680, 400)

#     def set_frame(self, turn, progress=1.0):
#         self.turn, self.progress = turn, progress
#         self.update()

#     def map_points(self):
#         xs = [h.x for h in self.hubs.values()]
#         ys = [h.y for h in self.hubs.values()]
#         dx, dy = max(xs) - min(xs), max(ys) - min(ys)
#         scale = min((self.width() - 150) / max(dx, 1),
#                     (self.height() - 130) / max(dy, 1), 230)
#         cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
#         return {name: QPointF(self.width() / 2 + (h.x - cx) * scale,
#                               self.height() / 2 - (h.y - cy) * scale)
#                 for name, h in self.hubs.items()}

#     def drone_points(self, frame, points):
#         groups = {}
#         for drone, position in frame.items():
#             groups.setdefault(position, []).append(drone)
#         result = {}
#         for position, drones in groups.items():
#             p = points[position[0]]
#             if len(position) == 2:
#                 q = points[position[1]]
#                 p = QPointF((p.x() + q.x()) / 2, (p.y() + q.y()) / 2)
#             n = len(drones)
#             columns = min(5, max(1, math.ceil(math.sqrt(n))))
#             for i, drone in enumerate(drones):
#                 x = (i % columns - (min(n, columns) - 1) / 2) * 29
#                 y = 33 + (i // columns) * 22
#                 if len(position) == 2:
#                     y -= 33
#                 result[drone] = QPointF(p.x() + x, p.y() + y)
#         return result

#     def paintEvent(self, event):
#         p = QPainter(self)
#         p.setRenderHint(QPainter.RenderHint.Antialiasing)
#         p.fillRect(self.rect(), QColor("#101824"))
#         points = self.map_points()
#         # Faint map grid.
#         p.setPen(QPen(QColor("#1b2939"), 1))
#         for x in range(16, self.width(), 28):
#             for y in range(16, self.height(), 28):
#                 p.drawPoint(x, y)
#         for a, b in self.links:
#             p.setPen(QPen(QColor("#3a4d64"), 3))
#             p.drawLine(points[a], points[b])
#         # Hubs stay fixed; the drones are animated independently below.
#         radius = 22 if len(points) <= 12 else 13
#         for name, pos in points.items():
#             h = self.hubs[name]
#             color = hub_color(h)
#             edge = color.lighter(155) if color.lightness() < 100 else color
#             fill = QColor(color)
#             fill.setAlpha(70)
#             if h.zone == "blocked":
#                 fill = QColor("#333b46")
#                 edge = QColor("#77808b")
#             pen = QPen(edge, 2)
#             if h.zone == "restricted":
#                 pen.setStyle(Qt.PenStyle.DashLine)
#             p.setPen(pen)
#             p.setBrush(fill)
#             p.drawEllipse(pos, radius, radius)
#             if name in (self.start, self.goal):
#                 p.setBrush(Qt.BrushStyle.NoBrush)
#                 p.drawEllipse(pos, radius + 5, radius + 5)
#             p.setFont(QFont("Sans Serif", 10 if len(points) <= 12 else 8))
#             p.setPen(edge)"""PySide6 visual replay for Fly-in. Run alone for the four-drone demo.
# Place in the Fly-in project root and pass a map path to replay your simulator.
# """
# from __future__ import annotations

# import argparse
# from contextlib import redirect_stdout
# from dataclasses import dataclass
# from io import StringIO
# from pathlib import Path
# import math
# import re
# import sys
# import time

# from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
# from PySide6.QtGui import QColor, QFont, QPainter, QPen
# from PySide6.QtWidgets import (
#     QApplication, QFrame, QHBoxLayout, QLabel, QMainWindow, QMessageBox,
#     QPushButton, QSlider, QVBoxLayout, QWidget,
# )


# @dataclass(frozen=True)
# class Hub:
#     x: int
#     y: int
#     color: str | None
#     zone: str = "normal"


# # Actual simple-fork map and the four turns supplied in the conversation.
# DEMO_HUBS = {
#     "start": Hub(0, 0, "green"),
#     "junction": Hub(1, 0, "yellow"),
#     "path_a": Hub(2, 1, "blue"),
#     "path_b": Hub(2, -1, "blue"),
#     "goal": Hub(3, 0, "red"),
# }
# DEMO_LINKS = [("start", "junction"), ("junction", "path_a"),
#               ("junction", "path_b"), ("path_a", "goal"), ("path_b", "goal")]
# DEMO_TRACE = """D1-junction D2-junction
# D1-path_a D2-path_b D3-junction D4-junction
# D1-goal D2-goal D3-path_a D4-path_b
# D3-goal D4-goal"""


# def load_project(map_path: Path):
#     """Use the existing project parser and simulator, not a second algorithm."""
#     from src.Parsers.map_parser import MapParser
#     from src.simulation.drone_traffic import drone_trafficing

#     parser = MapParser(map_path)
#     parser.parse()
#     hubs = {name: Hub(h.x, h.y, h.color, getattr(h.zone, "value", h.zone))
#             for name, h in parser.hubs.items()}
#     links = [(c.a, c.b) for c in parser.connections.values()]
#     output = StringIO()
#     with redirect_stdout(output):
#         drone_trafficing(map_path)
#     trace = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", output.getvalue())
#     return (hubs, links, parser.start_hub.name, parser.end_hub.name,
#             parser.num.num, trace, map_path.name)


# def make_frames(hubs, links, start, count, trace):
#     """One snapshot per printed turn; a connection is an intermediate position."""
#     states = {f"D{i}": (start,) for i in range(1, count + 1)}
#     frames = [states.copy()]
#     logs = ["All drones are at the start hub."]
#     edges = {frozenset(edge) for edge in links}
#     for line in trace.splitlines():
#         tokens = line.strip().split()
#         if not tokens or not any(re.match(r"^D\d+-", t) for t in tokens):
#             continue
#         seen = set()
#         for token in tokens:
#             parts = token.split("-")
#             drone, location = parts[0], tuple(parts[1:])
#             if drone not in states or drone in seen:
#                 raise ValueError(f"Invalid or repeated drone in turn {len(frames)}: {token}")
#             if len(location) == 1 and location[0] in hubs:
#                 pass
#             elif len(location) == 2 and frozenset(location) in edges:
#                 pass
#             else:
#                 raise ValueError(f"Unknown location: {token}")
#             seen.add(drone)
#             states[drone] = location
#         frames.append(states.copy())
#         logs.append("   ".join(tokens))
#     if len(frames) == 1:
#         raise ValueError("No movement lines found in the simulator output.")
#     return frames, logs


# def hub_color(hub: Hub) -> QColor:
#     color = QColor(hub.color or "#b3c2d5")
#     return color if color.isValid() else QColor("#b3c2d5")


# class MapView(QWidget):
#     def __init__(self, hubs, links, start, goal, frames):
#         super().__init__()
#         self.hubs, self.links = hubs, links
#         self.start, self.goal, self.frames = start, goal, frames
#         self.turn, self.progress = 0, 1.0
#         self.setMinimumSize(680, 400)

#     def set_frame(self, turn, progress=1.0):
#         self.turn, self.progress = turn, progress
#         self.update()

#     def map_points(self):
#         xs = [h.x for h in self.hubs.values()]
#         ys = [h.y for h in self.hubs.values()]
#         dx, dy = max(xs) - min(xs), max(ys) - min(ys)
#         scale = min((self.width() - 150) / max(dx, 1),
#                     (self.height() - 130) / max(dy, 1), 230)
#         cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
#         return {name: QPointF(self.width() / 2 + (h.x - cx) * scale,
#                               self.height() / 2 - (h.y - cy) * scale)
#                 for name, h in self.hubs.items()}

#     def drone_points(self, frame, points):
#         groups = {}
#         for drone, position in frame.items():
#             groups.setdefault(position, []).append(drone)
#         result = {}
#         for position, drones in groups.items():
#             p = points[position[0]]
#             if len(position) == 2:
#                 q = points[position[1]]
#                 p = QPointF((p.x() + q.x()) / 2, (p.y() + q.y()) / 2)
#             n = len(drones)
#             columns = min(5, max(1, math.ceil(math.sqrt(n))))
#             for i, drone in enumerate(drones):
#                 x = (i % columns - (min(n, columns) - 1) / 2) * 29
#                 y = 33 + (i // columns) * 22
#                 if len(position) == 2:
#                     y -= 33
#                 result[drone] = QPointF(p.x() + x, p.y() + y)
#         return result

#     def paintEvent(self, event):
#         p = QPainter(self)
#         p.setRenderHint(QPainter.RenderHint.Antialiasing)
#         p.fillRect(self.rect(), QColor("#101824"))
#         points = self.map_points()
#         # Faint map grid.
#         p.setPen(QPen(QColor("#1b2939"), 1))
#         for x in range(16, self.width(), 28):
#             for y in range(16, self.height(), 28):
#                 p.drawPoint(x, y)
#         for a, b in self.links:
#             p.setPen(QPen(QColor("#3a4d64"), 3))
#             p.drawLine(points[a], points[b])
#         # Hubs stay fixed; the drones are animated independently below.
#         radius = 22 if len(points) <= 12 else 13
#         for name, pos in points.items():
#             h = self.hubs[name]
#             color = hub_color(h)
#             edge = color.lighter(155) if color.lightness() < 100 else color
#             fill = QColor(color)
#             fill.setAlpha(70)
#             if h.zone == "blocked":
#                 fill = QColor("#333b46")
#                 edge = QColor("#77808b")
#             pen = QPen(edge, 2)
#             if h.zone == "restricted":
#                 pen.setStyle(Qt.PenStyle.DashLine)
#             p.setPen(pen)
#             p.setBrush(fill)
#             p.drawEllipse(pos, radius, radius)
#             if name in (self.start, self.goal):
#                 p.setBrush(Qt.BrushStyle.NoBrush)
#                 p.drawEllipse(pos, radius + 5, radius + 5)
#             p.setFont(QFont("Sans Serif", 10 if len(points) <= 12 else 8))
#             p.setPen(edge)
#             p.drawText(QRectF(pos.x() - 105, pos.y() - radius - 27, 210, 22),
#                        Qt.AlignmentFlag.AlignCenter, name)
#         before = self.frames[max(0, self.turn - 1)]
#         after = self.frames[self.turn]
#         a_points, b_points = self.drone_points(before, points), self.drone_points(after, points)
#         t = self.progress
#         t = t * t * (3 - 2 * t)
#         p.setFont(QFont("Sans Serif", 8, QFont.Weight.DemiBold))
#         for drone, b in b_points.items():
#             a = a_points[drone]
#             x, y = a.x() + (b.x() - a.x()) * t, a.y() + (b.y() - a.y()) * t
#             delivered = after[drone] == (self.goal,) and self.progress >= 1
#             p.setPen(QPen(QColor("#81e6b5" if delivered else "#8dd8ff"), 1))
#             p.setBrush(QColor("#174b3a" if delivered else "#193e58"))
#             rect = QRectF(x - 14, y - 10, 28, 20)
#             p.drawRoundedRect(rect, 5, 5)
#             p.setPen(QColor("#eaf6ff"))
#             p.drawText(rect, Qt.AlignmentFlag.AlignCenter, drone)
#         p.end()


# class ReplayWindow(QMainWindow):
#     def __init__(self, hubs, links, start, goal, count, trace, name):
#         super().__init__()
#         self.frames, self.logs = make_frames(hubs, links, start, count, trace)
#         self.goal, self.count = goal, count
#         self.turn = 0
#         self.playing = False
#         self.animating = False
#         self.started = 0.0
#         self.duration = 0.85
#         self.setWindowTitle("Fly-in | Drone traffic visualizer")
#         self.resize(1060, 650)
#         root = QWidget()
#         self.setCentralWidget(root)
#         layout = QVBoxLayout(root)
#         layout.setContentsMargins(22, 18, 22, 18)
#         layout.setSpacing(12)
#         heading = QLabel("FLY-IN  /  DRONE TRAFFIC")
#         heading.setObjectName("heading")
#         layout.addWidget(heading)
#         layout.addWidget(QLabel(f"{name}  ·  {count} drones  ·  {len(hubs)} hubs"))
#         self.status = QLabel()
#         self.status.setObjectName("status")
#         layout.addWidget(self.status)
#         self.view = MapView(hubs, links, start, goal, self.frames)
#         layout.addWidget(self.view, 1)
#         layout.addWidget(QLabel("Outlined hubs: start / goal   ·   Dashed hubs: restricted   ·   Green drone: delivered"))
#         self.log = QLabel()
#         self.log.setWordWrap(True)
#         self.log.setMinimumHeight(44)
#         self.log.setMaximumHeight(90)
#         self.log.setStyleSheet("font-family: monospace; color: #a7b9cd;")
#         layout.addWidget(self.log)
#         bar = QHBoxLayout()
#         self.play_button = QPushButton("Play")
#         self.play_button.clicked.connect(self.toggle)
#         bar.addWidget(self.play_button)
#         step = QPushButton("Next turn")
#         step.clicked.connect(self.step)
#         bar.addWidget(step)
#         reset = QPushButton("Reset")
#         reset.clicked.connect(self.reset)
#         bar.addWidget(reset)
#         self.slider = QSlider(Qt.Orientation.Horizontal)
#         self.slider.setRange(0, len(self.frames) - 1)
#         self.slider.valueChanged.connect(self.seek)
#         bar.addWidget(self.slider, 1)
#         bar.addWidget(QLabel("Speed"))
#         self.speed = QSlider(Qt.Orientation.Horizontal)
#         self.speed.setRange(25, 300)
#         self.speed.setValue(100)
#         self.speed.setFixedWidth(100)
#         self.speed.valueChanged.connect(lambda value: setattr(self, "duration", 0.85 * 100 / value))
#         bar.addWidget(self.speed)
#         layout.addLayout(bar)
#         self.timer = QTimer(self)
#         self.timer.setInterval(16)
#         self.timer.timeout.connect(self.tick)
#         self.timer.start()
#         self.setStyleSheet("""
#             QMainWindow, QWidget { background: #101824; color: #d6e0ee; }
#             QLabel#heading { font-size: 23px; font-weight: bold; color: #f0f5fc; }
#             QLabel#status { font-size: 16px; font-weight: bold; color: #8dd8ff; }
#             QPushButton { background: #263a50; color: #eef5ff; padding: 9px 16px;
#                           border: 1px solid #40566d; border-radius: 6px; }
#             QPushButton:hover { background: #36516c; }
#             QSlider::groove:horizontal { height: 5px; background: #34485e; }
#             QSlider::handle:horizontal { background: #8dd8ff; width: 14px;
#                                           margin: -5px 0; border-radius: 7px; }
#         """)
#         self.refresh()

#     def refresh(self):
#         delivered = sum(v == (self.goal,) for v in self.frames[self.turn].values())
#         self.status.setText(f"Turn {self.turn} / {len(self.frames) - 1}     |     Delivered {delivered} / {self.count}")
#         self.log.setText(self.logs[self.turn])
#         self.slider.blockSignals(True)
#         self.slider.setValue(self.turn)
#         self.slider.blockSignals(False)

#     def seek(self, turn):
#         self.playing = self.animating = False
#         self.play_button.setText("Play")
#         self.turn = turn
#         self.view.set_frame(turn)
#         self.refresh()

#     def reset(self):
#         self.seek(0)

#     def toggle(self):
#         if self.playing:
#             self.playing = False
#             self.play_button.setText("Play")
#             return
#         if self.turn == len(self.frames) - 1 and not self.animating:
#             self.reset()
#         self.playing = True
#         self.play_button.setText("Pause")
#         if not self.animating:
#             self.advance()

#     def step(self):
#         self.playing = False
#         self.play_button.setText("Play")
#         if not self.animating:
#             self.advance()

#     def advance(self):
#         if self.turn >= len(self.frames) - 1:
#             self.playing = False
#             self.play_button.setText("Play")
#             return
#         self.turn += 1
#         self.started = time.monotonic()
#         self.animating = True
#         self.view.set_frame(self.turn, 0)

#     def tick(self):
#         if not self.animating:
#             return
#         progress = min(1.0, (time.monotonic() - self.started) / self.duration)
#         self.view.set_frame(self.turn, progress)
#         if progress >= 1:
#             self.animating = False
#             self.refresh()
#             if self.playing:
#                 self.advance()


# def main():
#     cli = argparse.ArgumentParser(description=__doc__)
#     cli.add_argument("map", nargs="?", type=Path, help="Fly-in map file (optional)")
#     args = cli.parse_args()
#     app = QApplication(sys.argv[:1])
#     try:
#         data = (load_project(args.map) if args.map else
#                 (DEMO_HUBS, DEMO_LINKS, "start", "goal", 4, DEMO_TRACE, "Simple fork demo"))
#         window = ReplayWindow(*data)
#     except Exception as exc:
#         QMessageBox.critical(None, "Cannot load simulation", str(exc))
#         return 1
#     window.show()
#     return app.exec()


# if __name__ == "__main__":
#     sys.exit(main())

#             p.drawText(QRectF(pos.x() - 105, pos.y() - radius - 27, 210, 22),
#                        Qt.AlignmentFlag.AlignCenter, name)
#         before = self.frames[max(0, self.turn - 1)]
#         after = self.frames[self.turn]
#         a_points, b_points = self.drone_points(before, points), self.drone_points(after, points)
#         t = self.progress
#         t = t * t * (3 - 2 * t)
#         p.setFont(QFont("Sans Serif", 8, QFont.Weight.DemiBold))
#         for drone, b in b_points.items():
#             a = a_points[drone]
#             x, y = a.x() + (b.x() - a.x()) * t, a.y() + (b.y() - a.y()) * t
#             delivered = after[drone] == (self.goal,) and self.progress >= 1
#             p.setPen(QPen(QColor("#81e6b5" if delivered else "#8dd8ff"), 1))
#             p.setBrush(QColor("#174b3a" if delivered else "#193e58"))
#             rect = QRectF(x - 14, y - 10, 28, 20)
#             p.drawRoundedRect(rect, 5, 5)
#             p.setPen(QColor("#eaf6ff"))
#             p.drawText(rect, Qt.AlignmentFlag.AlignCenter, drone)
#         p.end()


# class ReplayWindow(QMainWindow):
#     def __init__(self, hubs, links, start, goal, count, trace, name):
#         super().__init__()
#         self.frames, self.logs = make_frames(hubs, links, start, count, trace)
#         self.goal, self.count = goal, count
#         self.turn = 0
#         self.playing = False
#         self.animating = False
#         self.started = 0.0
#         self.duration = 0.85
#         self.setWindowTitle("Fly-in | Drone traffic visualizer")
#         self.resize(1060, 650)
#         root = QWidget()
#         self.setCentralWidget(root)
#         layout = QVBoxLayout(root)
#         layout.setContentsMargins(22, 18, 22, 18)
#         layout.setSpacing(12)
#         heading = QLabel("FLY-IN  /  DRONE TRAFFIC")
#         heading.setObjectName("heading")
#         layout.addWidget(heading)
#         layout.addWidget(QLabel(f"{name}  ·  {count} drones  ·  {len(hubs)} hubs"))
#         self.status = QLabel()
#         self.status.setObjectName("status")
#         layout.addWidget(self.status)
#         self.view = MapView(hubs, links, start, goal, self.frames)
#         layout.addWidget(self.view, 1)
#         layout.addWidget(QLabel("Outlined hubs: start / goal   ·   Dashed hubs: restricted   ·   Green drone: delivered"))
#         self.log = QLabel()
#         self.log.setWordWrap(True)
#         self.log.setMinimumHeight(44)
#         self.log.setMaximumHeight(90)
#         self.log.setStyleSheet("font-family: monospace; color: #a7b9cd;")
#         layout.addWidget(self.log)
#         bar = QHBoxLayout()
#         self.play_button = QPushButton("Play")
#         self.play_button.clicked.connect(self.toggle)
#         bar.addWidget(self.play_button)
#         step = QPushButton("Next turn")
#         step.clicked.connect(self.step)
#         bar.addWidget(step)
#         reset = QPushButton("Reset")
#         reset.clicked.connect(self.reset)
#         bar.addWidget(reset)
#         self.slider = QSlider(Qt.Orientation.Horizontal)
#         self.slider.setRange(0, len(self.frames) - 1)
#         self.slider.valueChanged.connect(self.seek)
#         bar.addWidget(self.slider, 1)
#         bar.addWidget(QLabel("Speed"))
#         self.speed = QSlider(Qt.Orientation.Horizontal)
#         self.speed.setRange(25, 300)
#         self.speed.setValue(100)
#         self.speed.setFixedWidth(100)
#         self.speed.valueChanged.connect(lambda value: setattr(self, "duration", 0.85 * 100 / value))
#         bar.addWidget(self.speed)
#         layout.addLayout(bar)
#         self.timer = QTimer(self)
#         self.timer.setInterval(16)
#         self.timer.timeout.connect(self.tick)
#         self.timer.start()
#         self.setStyleSheet("""
#             QMainWindow, QWidget { background: #101824; color: #d6e0ee; }
#             QLabel#heading { font-size: 23px; font-weight: bold; color: #f0f5fc; }
#             QLabel#status { font-size: 16px; font-weight: bold; color: #8dd8ff; }
#             QPushButton { background: #263a50; color: #eef5ff; padding: 9px 16px;
#                           border: 1px solid #40566d; border-radius: 6px; }
#             QPushButton:hover { background: #36516c; }
#             QSlider::groove:horizontal { height: 5px; background: #34485e; }
#             QSlider::handle:horizontal { background: #8dd8ff; width: 14px;
#                                           margin: -5px 0; border-radius: 7px; }
#         """)
#         self.refresh()

#     def refresh(self):
#         delivered = sum(v == (self.goal,) for v in self.frames[self.turn].values())
#         self.status.setText(f"Turn {self.turn} / {len(self.frames) - 1}     |     Delivered {delivered} / {self.count}")
#         self.log.setText(self.logs[self.turn])
#         self.slider.blockSignals(True)
#         self.slider.setValue(self.turn)
#         self.slider.blockSignals(False)

#     def seek(self, turn):
#         self.playing = self.animating = False
#         self.play_button.setText("Play")
#         self.turn = turn
#         self.view.set_frame(turn)
#         self.refresh()

#     def reset(self):
#         self.seek(0)

#     def toggle(self):
#         if self.playing:
#             self.playing = False
#             self.play_button.setText("Play")
#             return
#         if self.turn == len(self.frames) - 1 and not self.animating:
#             self.reset()
#         self.playing = True
#         self.play_button.setText("Pause")
#         if not self.animating:
#             self.advance()

#     def step(self):
#         self.playing = False
#         self.play_button.setText("Play")
#         if not self.animating:
#             self.advance()

#     def advance(self):
#         if self.turn >= len(self.frames) - 1:
#             self.playing = False
#             self.play_button.setText("Play")
#             return
#         self.turn += 1
#         self.started = time.monotonic()
#         self.animating = True
#         self.view.set_frame(self.turn, 0)

#     def tick(self):
#         if not self.animating:
#             return
#         progress = min(1.0, (time.monotonic() - self.started) / self.duration)
#         self.view.set_frame(self.turn, progress)
#         if progress >= 1:
#             self.animating = False
#             self.refresh()
#             if self.playing:
#                 self.advance()


# def main():
#     cli = argparse.ArgumentParser(description=__doc__)
#     cli.add_argument("map", nargs="?", type=Path, help="Fly-in map file (optional)")
#     args = cli.parse_args()
#     app = QApplication(sys.argv[:1])
#     try:
#         data = (load_project(args.map) if args.map else
#                 (DEMO_HUBS, DEMO_LINKS, "start", "goal", 4, DEMO_TRACE, "Simple fork demo"))
#         window = ReplayWindow(*data)
#     except Exception as exc:
#         QMessageBox.critical(None, "Cannot load simulation", str(exc))
#         return 1
#     window.show()
#     return app.exec()


# if __name__ == "__main__":
#     sys.exit(main())
