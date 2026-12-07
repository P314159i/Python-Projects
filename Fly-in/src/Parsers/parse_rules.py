from pydantic import BaseModel, Field
from enum import Enum


class Zones(str, Enum):
    """Defines the valid zone types for hubs."""

    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


class Hubs(BaseModel):
    """Represents a hub with its coordinates, zone and capacity."""

    name: str = Field(min_length=1, pattern=r"^[^\s-]+$")
    x: int
    y: int
    zone: Zones = Zones.NORMAL
    color: str | None = None
    max_drone_capacity: int | float = Field(default=1, ge=1)


class Num(BaseModel):
    """Stores and validates the number of drones."""

    num: int = Field(ge=1)


class Connection(BaseModel):
    """Represents a connection between two hubs and its capacity."""

    a: str = Field(min_length=1, pattern=r"^[^\s-]+$")
    b: str = Field(min_length=1, pattern=r"^[^\s-]+$")
    max_link_capacity: int = Field(default=1, ge=1)
