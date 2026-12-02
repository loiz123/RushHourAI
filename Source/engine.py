from collections.abc import Sequence
from dataclasses import dataclass

from Source.state import State
from Source.vehicle import BoardSpec


@dataclass(frozen=True)
class Action:
    """Immutable Rush Hour action: slide a vehicle to a new anchor or EXIT target."""

    vehicle_id: str
    kind: str  # "SLIDE" or "EXIT"
    to_row: int
    to_col: int
    steps: int = 1

    @property
    def tie_break_key(self) -> tuple[str, int, int]:
        return (self.vehicle_id, self.to_row, self.to_col)

    def to_dict(self) -> dict[str, object]:
        if self.kind == "EXIT":
            return {"vehicle": self.vehicle_id, "action": "EXIT"}
        return {
            "vehicle": self.vehicle_id,
            "action": "SLIDE",
            "to": [self.to_row, self.to_col],
            "steps": self.steps,
        }

    def __str__(self) -> str:
        if self.kind == "EXIT":
            return f"{self.vehicle_id}: EXIT"
        return f"{self.vehicle_id}: SLIDE -> ({self.to_row}, {self.to_col})"


def is_goal(state: State) -> bool:
    return state.exited


def build_grid(board: BoardSpec, state: State) -> list[list[str | None]]:
    grid: list[list[str | None]] = [[None] * board.size for _ in range(board.size)]
    for v, (row, col) in zip(board.vehicles, state.positions):
        if state.exited and v.id == board.target:
            continue
        for d in range(v.length):
            r = row if v.orientation == "H" else row + d
            c = col + d if v.orientation == "H" else col
            grid[r][c] = v.id
    return grid


def actions(board: BoardSpec, state: State) -> list[Action]:
    """Generate all legal actions in deterministic tie-breaking order (vehicle_id, to_row, to_col)."""
    if state.exited:
        return []

    grid = build_grid(board, state)
    size = board.size
    result_actions: list[Action] = []

    for v, (row, col) in zip(board.vehicles, state.positions):
        if v.orientation == "H":
            left_cols: list[int] = []
            c = col - 1
            while c >= 0 and grid[row][c] is None:
                left_cols.append(c)
                c -= 1
            for target_col in reversed(left_cols):
                result_actions.append(
                    Action(v.id, "SLIDE", row, target_col, abs(col - target_col))
                )

            c = col + 1
            while c + v.length - 1 < size and grid[row][c + v.length - 1] is None:
                result_actions.append(
                    Action(v.id, "SLIDE", row, c, c - col)
                )
                c += 1

            # Target X can EXIT only when touching the right edge on the exit row.
            if v.id == board.target and row == board.exit_row and col + v.length == size:
                result_actions.append(Action(v.id, "EXIT", row, size, 1))
        else:
            up_rows: list[int] = []
            r = row - 1
            while r >= 0 and grid[r][col] is None:
                up_rows.append(r)
                r -= 1
            for target_row in reversed(up_rows):
                result_actions.append(
                    Action(v.id, "SLIDE", target_row, col, abs(row - target_row))
                )

            r = row + 1
            while r + v.length - 1 < size and grid[r + v.length - 1][col] is None:
                result_actions.append(
                    Action(v.id, "SLIDE", r, col, r - row)
                )
                r += 1

    return result_actions


def result(board: BoardSpec, state: State, action: Action) -> State:
    """Apply an action and return a new immutable State without mutating the input state."""
    if state.exited:
        raise ValueError("Cannot apply action to a goal state where target has already exited.")

    if action.kind == "EXIT":
        if action.vehicle_id != board.target:
            raise ValueError(f"Only target vehicle '{board.target}' can EXIT.")
        return State(positions=state.positions, exited=True)

    if action.kind == "SLIDE":
        idx = board.index_of(action.vehicle_id)
        new_positions = (
            state.positions[:idx]
            + ((action.to_row, action.to_col),)
            + state.positions[idx + 1 :]
        )
        return State(positions=new_positions, exited=False)

    raise ValueError(f"Unknown action kind: {action.kind!r}")


def verify_solution(
    board: BoardSpec, initial: State, action_seq: Sequence[Action]
) -> tuple[bool, str]:
    """Replay an action sequence on the engine and verify it legally reaches goal."""
    current = initial
    for step_idx, act in enumerate(action_seq, start=1):
        legal = actions(board, current)
        if act not in legal:
            return False, f"Illegal action at step {step_idx}: {act}"
        current = result(board, current, act)
    if not is_goal(current):
        return False, "Final state is not a goal state (target did not EXIT)."
    return True, "OK"
