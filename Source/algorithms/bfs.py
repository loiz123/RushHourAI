from collections import deque

from Source.engine import Action, actions, is_goal, result
from Source.search_utils import (
    ResourceTracker,
    SearchLimits,
    SearchResult,
    action_cost,
    reconstruct_path,
)
from Source.state import State
from Source.vehicle import BoardSpec


def solve(
    board: BoardSpec,
    initial: State,
    cost_mode: str = "uniform",
    limits: SearchLimits | None = None,
) -> SearchResult:
    cfg = limits or SearchLimits()
    expanded = 0
    generated = 0

    with ResourceTracker(cfg) as tracker:
        visited: set[State] = {initial}
        parents: dict[State, tuple[State | None, Action | None]] = {initial: (None, None)}
        queue: deque[tuple[State, int]] = deque([(initial, 0)])

        while queue:
            limit_status = tracker.check_limits()
            if limit_status is not None:
                return SearchResult(
                    status=limit_status,
                    expanded=expanded,
                    generated=generated,
                    runtime_ms=tracker.elapsed_ms(),
                    peak_memory_mb=tracker.peak_mb(),
                    cost_mode=cost_mode,
                )

            state, g_cost = queue.popleft()
            if is_goal(state):
                path = reconstruct_path(parents, state)
                return SearchResult(
                    status="SOLVED",
                    actions=path,
                    total_cost=g_cost,
                    path_length=len(path),
                    expanded=expanded,
                    generated=generated,
                    runtime_ms=tracker.elapsed_ms(),
                    peak_memory_mb=tracker.peak_mb(),
                    cost_mode=cost_mode,
                )

            expanded += 1
            for act in actions(board, state):
                next_state = result(board, state, act)
                if next_state not in visited:
                    visited.add(next_state)
                    parents[next_state] = (state, act)
                    generated += 1
                    step_cost = action_cost(board, act, cost_mode)
                    queue.append((next_state, g_cost + step_cost))

        return SearchResult(
            status="UNSOLVABLE",
            expanded=expanded,
            generated=generated,
            runtime_ms=tracker.elapsed_ms(),
            peak_memory_mb=tracker.peak_mb(),
            cost_mode=cost_mode,
        )
