from dataclasses import dataclass


@dataclass(frozen=True)
class VehicleSpec:
    """Immutable static properties of a vehicle."""

    id: str
    orientation: str  # "H" or "V"
    length: int  # 2 or 3


@dataclass(frozen=True)
class BoardSpec:
    """Immutable board configuration with vehicles ordered by normalized ID."""

    size: int
    target: str
    exit_edge: str
    exit_row: int
    vehicles: tuple[VehicleSpec, ...]

    def __post_init__(self) -> None:
        ordered = tuple(sorted(self.vehicles, key=lambda v: v.id))
        object.__setattr__(self, "vehicles", ordered)

    @property
    def target_index(self) -> int:
        for i, v in enumerate(self.vehicles):
            if v.id == self.target:
                return i
        raise ValueError(f"Target vehicle '{self.target}' not found on board")

    def index_of(self, vehicle_id: str) -> int:
        for i, v in enumerate(self.vehicles):
            if v.id == vehicle_id:
                return i
        raise KeyError(f"Unknown vehicle id: '{vehicle_id}'")
