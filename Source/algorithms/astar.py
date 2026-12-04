import heapq
import itertools
from collections.abc import Callable

from Source.algorithms.heuristic import blocking_cars_heuristic, zero_heuristic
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
    heuristic_fn: Callable[[BoardSpec, State], int] | None = None,
    use_heuristic: bool = True,
) -> SearchResult:
    cfg = limits or SearchLimits()
    h_fn = (
        heuristic_fn
        if heuristic_fn is not None
        else (blocking_cars_heuristic if use_heuristic else zero_heuristic)
    )
    expanded = 0
    generated = 0
    counter = itertools.count()

    with ResourceTracker(cfg) as tracker:
        best_g: dict[State, int] = {initial: 0}
        parents: dict[State, tuple[State | None, Action | None]] = {initial: (None, None)}
        h0 = h_fn(board, initial)
        pq: list[tuple[int, int, int, int, State]] = [(h0, h0, next(counter), 0, initial)]

        while pq:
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

            _f_cost, _h_cost, _tie, g_cost, state = heapq.heappop(pq)
            if g_cost > best_g.get(state, float("inf")):
                continue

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
                new_g = g_cost + action_cost(board, act, cost_mode)
                if new_g < best_g.get(next_state, float("inf")):
                    best_g[next_state] = new_g
                    parents[next_state] = (state, act)
                    h_val = h_fn(board, next_state)
                    generated += 1
                    heapq.heappush(
                        pq, (new_g + h_val, h_val, next(counter), new_g, next_state)
                    )

        return SearchResult(
            status="UNSOLVABLE",
            expanded=expanded,
            generated=generated,
            runtime_ms=tracker.elapsed_ms(),
            peak_memory_mb=tracker.peak_mb(),
            cost_mode=cost_mode,
        )
