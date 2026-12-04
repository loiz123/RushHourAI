from Source.engine import is_goal
from Source.state import State
from Source.vehicle import BoardSpec


def blocking_cars_heuristic(board: BoardSpec, state: State) -> int:
    if is_goal(state):
        return 0

    target_idx = board.target_index
    target_spec = board.vehicles[target_idx]
    target_row, target_col = state.positions[target_idx]
    front_col = target_col + target_spec.length

    blocking = 0
    for idx, v in enumerate(board.vehicles):
        if idx == target_idx:
            continue
        vr, vc = state.positions[idx]
        if v.orientation == "H":
            if vr == target_row and vc >= front_col:
                blocking += 1
        else:
            if vc >= front_col and vr <= target_row < vr + v.length:
                blocking += 1

    return 1 + blocking


def zero_heuristic(board: BoardSpec, state: State) -> int:
    return 0
