from pydantic import BaseModel, Field


class Drone(BaseModel):
    """Represent a drone's identity, current position, and route."""

    name: str
    current_hub: str
    path: list[str]
    in_restricted: bool = False

    @property
    def next_hub(self) -> str | None:
        position = self.path.index(self.current_hub)
        if position + 1 >= len(self.path):
            return None # that returns next_hub == None for when we reached target only
        return self.path[position + 1]

    @property
    def start(self) -> str:
        return self.path[0]

    @property
    def end(self) -> str:
        return self.path[-1]
