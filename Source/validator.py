from typing import Any


class ValidationError(ValueError):
    """Raised when a puzzle JSON configuration violates Rush Hour rules or schema."""


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def validate_puzzle(data: Any) -> None:
    if not isinstance(data, dict):
        raise ValidationError("Root JSON value must be an object.")

    for key in ("size", "target", "exit", "vehicles"):
        if key not in data:
            raise ValidationError(f"Missing required field: '{key}'.")

    size = data["size"]
    if not _is_int(size) or size not in (6, 7):
        raise ValidationError(f"Field 'size' must be integer 6 or 7, got {size!r}.")

    target = data["target"]
    if not isinstance(target, str) or not target.strip():
        raise ValidationError("Field 'target' must be a non-empty string.")

    exit_cfg = data["exit"]
    if not isinstance(exit_cfg, dict):
        raise ValidationError("Field 'exit' must be an object.")
    if "edge" not in exit_cfg or "row" not in exit_cfg:
        raise ValidationError("Field 'exit' must contain 'edge' and 'row'.")
    if exit_cfg["edge"] != "right":
        raise ValidationError(f"Exit edge must be 'right', got {exit_cfg['edge']!r}.")
    exit_row = exit_cfg["row"]
    if not _is_int(exit_row) or not (0 <= exit_row < size):
        raise ValidationError(
            f"Exit row must be an integer in [0, {size - 1}], got {exit_row!r}."
        )

    vehicles = data["vehicles"]
    if not isinstance(vehicles, list) or len(vehicles) == 0:
        raise ValidationError("Field 'vehicles' must be a non-empty list.")

    occupied: dict[tuple[int, int], str] = {}
    seen_ids: set[str] = set()
    target_vehicle: dict[str, Any] | None = None

    for idx, v in enumerate(vehicles):
        if not isinstance(v, dict):
            raise ValidationError(f"Vehicle at index {idx} must be an object.")
        for field in ("id", "orientation", "row", "col", "length"):
            if field not in v:
                raise ValidationError(
                    f"Vehicle at index {idx} is missing required field '{field}'."
                )

        vid = v["id"]
        if not isinstance(vid, str) or not vid.strip():
            raise ValidationError(f"Vehicle at index {idx} has invalid id {vid!r}.")
        if vid in seen_ids:
            raise ValidationError(f"Duplicate vehicle id: '{vid}'.")
        seen_ids.add(vid)

        orientation = v["orientation"]
        if orientation not in ("H", "V"):
            raise ValidationError(
                f"Vehicle '{vid}' orientation must be 'H' or 'V', got {orientation!r}."
            )

        length = v["length"]
        if not _is_int(length) or length not in (2, 3):
            raise ValidationError(
                f"Vehicle '{vid}' length must be integer 2 or 3, got {length!r}."
            )

        row, col = v["row"], v["col"]
        if not _is_int(row) or not _is_int(col):
            raise ValidationError(
                f"Vehicle '{vid}' row/col must be integers, got ({row!r}, {col!r})."
            )

        cells = [
            (row, col + d) if orientation == "H" else (row + d, col)
            for d in range(length)
        ]
        for r, c in cells:
            if not (0 <= r < size and 0 <= c < size):
                raise ValidationError(
                    f"Vehicle '{vid}' goes out of bounds at ({r}, {c}) on {size}x{size} board."
                )
            if (r, c) in occupied:
                raise ValidationError(
                    f"Vehicle '{vid}' overlaps with '{occupied[(r, c)]}' at ({r}, {c})."
                )
            occupied[(r, c)] = vid

        if vid == target:
            target_vehicle = v

    if target_vehicle is None:
        raise ValidationError(f"Target vehicle '{target}' not found in 'vehicles'.")
    if target_vehicle["orientation"] != "H":
        raise ValidationError(
            f"Target vehicle '{target}' must have orientation 'H', got {target_vehicle['orientation']!r}."
        )
    if target_vehicle["row"] != exit_row:
        raise ValidationError(
            f"Target vehicle '{target}' is on row {target_vehicle['row']}, "
            f"but exit is on row {exit_row}."
        )
