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
    depth_limited = False

    with ResourceTracker(cfg) as tracker:
        best_depth: dict[State, int] = {initial: 0}
        parents: dict[State, tuple[State | None, Action | None]] = {initial: (None, None)}
        stack: list[tuple[State, int, int]] = [(initial, 0, 0)]

        while stack:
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

            state, depth, g_cost = stack.pop()
            if depth > best_depth.get(state, cfg.max_depth + 1):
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

            if depth >= cfg.max_depth:
                depth_limited = True
                continue

            expanded += 1
            legal = actions(board, state)
            for act in reversed(legal):
                next_state = result(board, state, act)
                next_depth = depth + 1
                if next_depth < best_depth.get(next_state, cfg.max_depth + 1):
                    best_depth[next_state] = next_depth
                    parents[next_state] = (state, act)
                    step_cost = action_cost(board, act, cost_mode)
                    generated += 1
                    stack.append((next_state, next_depth, g_cost + step_cost))

        return SearchResult(
            status="UNSOLVABLE",
            expanded=expanded,
            generated=generated,
            runtime_ms=tracker.elapsed_ms(),
            peak_memory_mb=tracker.peak_mb(),
            cost_mode=cost_mode,
            error="Depth limit reached without finding solution." if depth_limited else None,
        )
