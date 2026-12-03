import time
import tracemalloc
from dataclasses import dataclass, field

from Source.engine import Action
from Source.state import State
from Source.vehicle import BoardSpec

VALID_STATUSES = ("SOLVED", "UNSOLVABLE", "TIMEOUT", "OUT_OF_MEMORY", "INVALID")


@dataclass(frozen=True)
class SearchLimits:
    timeout_sec: float = 30.0
    max_memory_mb: float = 512.0
    max_depth: int = 80


@dataclass
class SearchResult:
    status: str
    actions: list[Action] = field(default_factory=list)
    total_cost: int = 0
    path_length: int = 0
    expanded: int = 0
    generated: int = 0
    runtime_ms: float = 0.0
    peak_memory_mb: float = 0.0
    cost_mode: str = "uniform"
    error: str | None = None

    def to_dict(self) -> dict[str, object]:
        data: dict[str, object] = {
            "status": self.status,
            "actions": [a.to_dict() for a in self.actions],
            "total_cost": self.total_cost,
            "path_length": self.path_length,
            "expanded": self.expanded,
            "generated": self.generated,
            "runtime_ms": round(self.runtime_ms, 3),
            "peak_memory_mb": round(self.peak_memory_mb, 4),
            "cost_mode": self.cost_mode,
        }
        if self.error:
            data["error"] = self.error
        return data


def action_cost(board: BoardSpec, action: Action, cost_mode: str = "uniform") -> int:
    """Return positive step cost for an action under the chosen cost model."""
    if cost_mode == "uniform":
        return 1
    if cost_mode == "distance":
        return 1 if action.kind == "EXIT" else action.steps
    if cost_mode == "vehicle_length":
        if action.kind == "EXIT":
            return 1
        return board.vehicles[board.index_of(action.vehicle_id)].length
    raise ValueError(f"Unknown cost_mode: {cost_mode!r}")


def reconstruct_path(
    parents: dict[State, tuple[State | None, Action | None]], goal: State
) -> list[Action]:
    path: list[Action] = []
    cur: State | None = goal
    while cur is not None:
        prev, act = parents[cur]
        if act is not None:
            path.append(act)
        cur = prev
    path.reverse()
    return path


class ResourceTracker:
    """Tracks elapsed time and peak Python heap memory, checking SearchLimits."""

    def __init__(self, limits: SearchLimits) -> None:
        self.limits = limits
        self._start = 0.0
        self._was_tracing = False

    def __enter__(self) -> "ResourceTracker":
        self._was_tracing = tracemalloc.is_tracing()
        if not self._was_tracing:
            tracemalloc.start()
        else:
            tracemalloc.reset_peak()
        self._start = time.perf_counter()
        return self

    def __exit__(self, *_args: object) -> None:
        if not self._was_tracing and tracemalloc.is_tracing():
            tracemalloc.stop()

    def elapsed_ms(self) -> float:
        return (time.perf_counter() - self._start) * 1000.0

    def peak_mb(self) -> float:
        if not tracemalloc.is_tracing():
            return 0.0
        _cur, peak = tracemalloc.get_traced_memory()
        return peak / (1024 * 1024)

    def check_limits(self) -> str | None:
        if (time.perf_counter() - self._start) > self.limits.timeout_sec:
            return "TIMEOUT"
        if self.peak_mb() > self.limits.max_memory_mb:
            return "OUT_OF_MEMORY"
        return None
