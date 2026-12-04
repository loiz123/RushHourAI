import heapq
import itertools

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
    counter = itertools.count()

    with ResourceTracker(cfg) as tracker:
        best_g: dict[State, int] = {initial: 0}
        parents: dict[State, tuple[State | None, Action | None]] = {initial: (None, None)}
        pq: list[tuple[int, int, State]] = [(0, next(counter), initial)]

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

            g_cost, _tie, state = heapq.heappop(pq)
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
                    generated += 1
                    heapq.heappush(pq, (new_g, next(counter), next_state))

        return SearchResult(
            status="UNSOLVABLE",
            expanded=expanded,
            generated=generated,
            runtime_ms=tracker.elapsed_ms(),
            peak_memory_mb=tracker.peak_mb(),
            cost_mode=cost_mode,
        )
