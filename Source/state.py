from dataclasses import dataclass

from Source.vehicle import BoardSpec


@dataclass(frozen=True)
class State:
    """Minimal immutable puzzle state: anchor (row, col) per vehicle in ID order + exited flag."""

    positions: tuple[tuple[int, int], ...]
    exited: bool = False

    def canonical_key(self) -> tuple[tuple[tuple[int, int], ...], bool]:
        return (self.positions, self.exited)

    def position_of(self, board: BoardSpec, vehicle_id: str) -> tuple[int, int]:
        return self.positions[board.index_of(vehicle_id)]
