import re
from pathlib import Path
from pydantic import ValidationError
from .parse_rules import Hubs, Zones, Num, Connection


class MapParser:
    """Receives and validates a Fly-in map file."""

    def __init__(self, path: str | Path) -> None:
        self.path = path
        self.num: Num | None = None
        self.start_hub: Hubs | None = None
        self.end_hub: Hubs | None = None
        self.hubs: dict[str, Hubs] = {}
        self.hub_lines: dict[str, int] = {}
        self.connections: dict[frozenset[str], Connection] = {}
        self.error: list[tuple[str, str]] = []
        self._parsed = False
        with open(path, "r") as file:
            self.lines = file.readlines()
        self.parse()

    def parse(self) -> None:
        """Parses the entire map."""

        if not self._parsed:
            self._parse_drone()
            self._parse_hubs()
            self._parse_connections()
            self._check_unknown_lines()
            self._parsed = True

        if self.error:
            messages = "\n".join(
                f"{kind}: {message}"
                for kind, message in self.error
            )
            raise ValueError(messages)

    def _parse_drone(self) -> None:
        """Reads and validates the drone count."""

        first_line_num: int | None = None

        for line_num, line in enumerate(self.lines, 1):
            line = line.split("#", 1)[0].strip()

            if not line:
                continue

            first_line_num = line_num

            if line in ("nb_drone", "nb_drone:", "nb_drones", "nb_drones:"):
                self.error.append((
                    "ValueError",
                    f"[{line_num}] No drone number found"
                ))
            else:
                match = re.fullmatch(r"nb_drones:\s*(.*)", line)

                if match is None:
                    self.error.append((
                        "ValueError",
                        f"[{line_num}] No nb_drones found"
                    ))
                elif not match.group(1).strip():
                    self.error.append((
                        "ValueError",
                        f"[{line_num}] No drone number found"
                    ))
                else:
                    try:
                        number = int(match.group(1))
                    except ValueError:
                        self.error.append((
                            "ValueError",
                            f"[{line_num}] Invalid drone number"
                        ))
                    else:
                        try:
                            self.num = Num(num=number)
                        except ValidationError as err:
                            for issue in err.errors():
                                self.error.append((
                                    "ValidationError",
                                    f"[{line_num}] "
                                    f"{issue['loc']}: {issue['msg']}"
                                ))
            break

        if first_line_num is None:
            self.error.append((
                "ValueError", "[1] No drone count found"
            ))
            return

        for n, later_line in enumerate(
            self.lines[first_line_num:], first_line_num + 1
        ):
            later_line = later_line.split("#", 1)[0].strip()

            if later_line.startswith("nb_drones"):
                self.error.append((
                    "ValueError",
                    f"[{n}: {later_line}] Duplicate drone count"
                ))

    def _parse_hubs(self) -> None:
        """Read hub definitions and check for both endpoints."""

        for line_num, line in enumerate(self.lines, 1):
            line = line.split("#", 1)[0].strip()
            if not line.startswith(("start_hub", "end_hub", "hub")):
                continue

            match = re.fullmatch(
                r"(start_hub|end_hub|hub):\s+"
                r"([^\s-]+)\s+(-?\d+)\s+(-?\d+)"
                r"(?:\s+\[([^\[\]]+)\])?", line
            )
            if match is None:
                self.error.append((
                    "ValueError",
                    f"[{line_num}: {line}] Invalid hub definition"
                ))
                continue

            hub_type, name, x, y, tags = match.groups("")
            metadata = self._parse_metadata(tags.split(), line_num, line)
            if metadata is None:
                continue

            hub = self._validate_hub(
                hub_type, name, int(x), int(y), metadata, line_num
            )
            if hub is not None:
                self._register_hub(hub_type, hub, line_num, line)

        if self.start_hub is None:
            self.error.append((
                "ValueError",
                f"[{len(self.lines) + 1}] No start hub found"
            ))

        if self.end_hub is None:
            self.error.append((
                "ValueError",
                f"[{len(self.lines) + 1}] No end hub found"
            ))

    def _parse_metadata(
        self, tags: list[str], line_num: int, line: str
    ) -> dict[str, str] | None:
        """Parse hub tags and reject unknown or duplicate keys."""

        metadata: dict[str, str] = {}
        for tag in tags:
            pair = re.fullmatch(r"(zone|color|max_drones)=([^=]+)", tag)
            if pair is None or pair.group(1) in metadata:
                self.error.append((
                    "ValueError",
                    f"[{line_num}: {line}] Invalid metadata"
                ))
                return None

            metadata[pair.group(1)] = pair.group(2)

        return metadata

    def _validate_hub(
        self, hub_type: str, name: str, x: int, y: int,
        metadata: dict[str, str], line_num: int
    ) -> Hubs | None:
        """Apply zone and capacity rules and build a validated hub."""

        try:
            zone = Zones(metadata.get("zone", "normal"))
            max_drone_capacity: int | float
            if hub_type == "hub":
                max_drone_capacity = int(metadata.get("max_drones", "1"))
            else:
                max_drone_capacity = float("inf")
        except ValueError:
            self.error.append((
                "ValueError",
                f"[{line_num}] Invalid metadata"
            ))
            return None

        try:
            return Hubs(
                name=name,
                x=x,
                y=y,
                zone=zone,
                color=metadata.get("color"),
                max_drone_capacity=max_drone_capacity
            )
        except ValidationError as err:
            for issue in err.errors():
                self.error.append((
                    "ValidationError",
                    f"[{line_num}] {issue['loc']}: {issue['msg']}"
                ))
            return None

    def _register_hub(
        self, hub_type: str, hub: Hubs, line_num: int, line: str
    ) -> None:
        """Reject duplicates and store the hub and its source line."""

        if hub_type == "start_hub" and self.start_hub is not None:
            self.error.append((
                "ValueError",
                f"[{line_num}: {line}] Duplicate start hub"
            ))
            return

        if hub_type == "end_hub" and self.end_hub is not None:
            self.error.append((
                "ValueError",
                f"[{line_num}: {line}] Duplicate end hub"
            ))
            return

        if hub.name in self.hubs:
            self.error.append((
                "ValueError",
                f"[{line_num}: {line}] Duplicate hub name: {hub.name}"
            ))
            return

        self.hubs[hub.name] = hub
        self.hub_lines[hub.name] = line_num
        if hub_type == "start_hub":
            self.start_hub = hub
        elif hub_type == "end_hub":
            self.end_hub = hub

    def _parse_connections(self) -> None:
        """Read and validate connections."""

        for line_num, line in enumerate(self.lines, 1):
            line = line.split("#", 1)[0].strip()

            if not line.startswith("connection:"):
                continue

            match = re.fullmatch(
                r"connection:\s+([^\s-]+)-([^\s-]+)"
                r"(?:\s+\[max_link_capacity=([^\]]*)\])?",
                line
            )

            if match is None:
                self.error.append((
                    "ValueError",
                    f"[{line_num}: {line}] Invalid connection syntax"
                ))
                continue

            a, b = match.group(1), match.group(2)

            if a not in self.hubs or b not in self.hubs:
                self.error.append((
                    "ValueError",
                    f"[{line_num}: {line}] Undefined connection hub"
                ))
                continue

            if (
                self.hub_lines[a] >= line_num
                or self.hub_lines[b] >= line_num
            ):
                self.error.append((
                    "ValueError",
                    f"[{line_num}: {line}] "
                    "Connection hub defined too late"
                ))
                continue

            try:
                capacity = (
                    int(match.group(3))
                    if match.group(3) is not None else 1
                )
            except ValueError:
                self.error.append((
                    "ValueError",
                    f"[{line_num}: {line}] Invalid connection capacity"
                ))
                continue

            try:
                connection = Connection(
                    a=a,
                    b=b,
                    max_link_capacity=capacity
                )
            except ValidationError as err:
                for issue in err.errors():
                    self.error.append((
                        "ValidationError",
                        f"[{line_num}] "
                        f"{issue['loc']}: {issue['msg']}"
                    ))
                continue

            edge = frozenset((a, b))

            if edge in self.connections:
                self.error.append((
                    "ValueError",
                    f"[{line_num}: {line}] Duplicate connection"
                ))
                continue

            self.connections[edge] = connection

    def _check_unknown_lines(self) -> None:
        """ checks unknown lies Duh..."""

        valid_prefixes = (
            "nb_drones:",
            "start_hub:",
            "end_hub:",
            "hub:",
            "connection:"
        )

        first_seen = False

        for line_num, line in enumerate(self.lines, 1):
            line = line.split("#", 1)[0].strip()

            if not line:
                continue

            if not first_seen:
                first_seen = True
                continue

            if line.startswith("nb_drones"):
                continue

            if not line.startswith(valid_prefixes):
                self.error.append((
                    "ValueError",
                    f"[{line_num}: {line}] Unknown line"
                ))

# def main() -> None:
#     parser = MapParser("thest.txt")

#     for i in range(2):
#         try:
#             parser.parse()
#             print("Parsing successful")
#         except ValueError as e:
#             print(e)

# if __name__ == "__main__":
#     main()
