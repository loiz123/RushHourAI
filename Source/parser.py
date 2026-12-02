import json
from pathlib import Path
from typing import Any

from Source.state import State
from Source.validator import ValidationError, validate_puzzle
from Source.vehicle import BoardSpec, VehicleSpec


def parse_puzzle(data: Any) -> tuple[BoardSpec, State]:
    """Validate raw JSON dict and return immutable (BoardSpec, initial State)."""
    validate_puzzle(data)

    # Sort vehicles by normalized ID order so State.positions is canonical.
    raw_vehicles = sorted(data["vehicles"], key=lambda v: v["id"])
    specs = tuple(
        VehicleSpec(id=v["id"], orientation=v["orientation"], length=v["length"])
        for v in raw_vehicles
    )
    positions = tuple((v["row"], v["col"]) for v in raw_vehicles)

    board = BoardSpec(
        size=data["size"],
        target=data["target"],
        exit_edge=data["exit"]["edge"],
        exit_row=data["exit"]["row"],
        vehicles=specs,
    )
    return board, State(positions=positions, exited=False)


def load_puzzle(path: str | Path) -> tuple[BoardSpec, State]:
    """Read a puzzle JSON file, validate it, and return (BoardSpec, initial State)."""
    file_path = Path(path)
    try:
        raw = json.loads(file_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValidationError(f"Failed to read JSON file '{file_path}': {exc}") from exc
    return parse_puzzle(raw)
