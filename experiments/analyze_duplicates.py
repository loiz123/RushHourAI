"""Measure duplicate-state encounters for BFS and A*(h), and verify BFS vs UCS & vehicle_length stats."""

from __future__ import annotations

import csv
import heapq
import itertools
import sys
from collections import deque
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from Source.algorithms.heuristic import blocking_cars_heuristic
from Source.engine import actions, is_goal, result
from Source.parser import load_puzzle
from Source.search_utils import action_cost

CSV_PATH = ROOT_DIR / "experiments" / "results.csv"


def count_bfs_duplicates(board, initial, cost_mode: str = "uniform") -> dict[str, int]:
    visited = {initial}
    queue = deque([(initial, 0)])
    expanded = 0
    generated = 0
    duplicates = 0

    while queue:
        state, g_cost = queue.popleft()
        if is_goal(state):
            break
        expanded += 1
        for act in actions(board, state):
            nxt = result(board, state, act)
            if nxt in visited:
                duplicates += 1
            else:
                visited.add(nxt)
                generated += 1
                queue.append((nxt, g_cost + action_cost(board, act, cost_mode)))

    return {"expanded": expanded, "generated": generated, "duplicates": duplicates}


def count_astar_duplicates(board, initial, cost_mode: str = "uniform") -> dict[str, int]:
    best_g = {initial: 0}
    counter = itertools.count()
    h0 = blocking_cars_heuristic(board, initial)
    pq = [(h0, h0, next(counter), 0, initial)]
    expanded = 0
    generated = 0
    duplicates = 0

    while pq:
        _f, _h, _tie, g_cost, state = heapq.heappop(pq)
        if g_cost > best_g.get(state, float("inf")):
            continue
        if is_goal(state):
            break
        expanded += 1
        for act in actions(board, state):
            nxt = result(board, state, act)
            new_g = g_cost + action_cost(board, act, cost_mode)
            if new_g < best_g.get(nxt, float("inf")):
                best_g[nxt] = new_g
                generated += 1
                nh = blocking_cars_heuristic(board, nxt)
                heapq.heappush(pq, (new_g + nh, nh, next(counter), new_g, nxt))
            else:
                duplicates += 1

    return {"expanded": expanded, "generated": generated, "duplicates": duplicates}


def main() -> None:
    with CSV_PATH.open("r", encoding="utf-8", newline="") as f:
        rows = {(r["test_case"], r["algo"], r["cost_mode"]): r for r in csv.DictReader(f)}

    # 1. Verify BFS vs UCS (uniform) across all 15 valid tests
    tcs = sorted({k[0] for k in rows})
    diffs = []
    for tc in tcs:
        b, u = rows[(tc, "BFS", "uniform")], rows[(tc, "UCS", "uniform")]
        if any(
            b[col] != u[col]
            for col in ("status", "path_length", "total_cost", "expanded", "generated")
        ):
            diffs.append(tc)
    print(f"BFS vs UCS (uniform) diffs across {len(tcs)} tests: {len(diffs)} {diffs}")

    # 2. Measure duplicates on representative tests (uniform)
    print("\n=== Duplicate-state counts (cost_mode = uniform) ===")
    print(f"{'Test':<16} {'Algo':<7} {'Expanded':>8} {'Generated':>9} {'DupPruned':>10} {'TotalSucc':>10} {'DupRate':>8}")
    for tc in ("medium_04.json", "hard_01.json", "hard_02.json", "hard_03.json", "hard_04.json"):
        board, initial = load_puzzle(str(ROOT_DIR / "tests" / tc))
        for algo_key, algo_label, fn in (
            ("BFS", "BFS", count_bfs_duplicates),
            ("ASTAR_H", "A*(h)", count_astar_duplicates),
        ):
            stats = fn(board, initial, "uniform")
            ref = rows[(tc, algo_key, "uniform")]
            assert stats["expanded"] == int(ref["expanded"]), f"Expanded mismatch on {tc} {algo_key}"
            assert stats["generated"] == int(ref["generated"]), f"Generated mismatch on {tc} {algo_key}"
            total_succ = stats["generated"] + stats["duplicates"]
            rate = (stats["duplicates"] / total_succ * 100.0) if total_succ else 0.0
            print(
                f"{tc:<16} {algo_label:<7} {stats['expanded']:>8} {stats['generated']:>9} "
                f"{stats['duplicates']:>10} {total_succ:>10} {rate:>7.1f}%"
            )

    # 3. Print vehicle_length vs uniform vs distance comparison from results.csv
    print("\n=== UCS & BFS across 3 cost modes (selected tests) ===")
    for tc in ("medium_01.json", "medium_04.json", "hard_01.json", "hard_02.json", "hard_03.json", "hard_04.json"):
        print(f"\n[{tc}]")
        for cm in ("uniform", "distance", "vehicle_length"):
            b = rows[(tc, "BFS", cm)]
            u = rows[(tc, "UCS", cm)]
            a = rows[(tc, "ASTAR_H", cm)]
            print(
                f"  {cm:<14} | BFS: len={b['path_length']:>2} cost={b['total_cost']:>2} exp={b['expanded']:>4} | "
                f"UCS: len={u['path_length']:>2} cost={u['total_cost']:>2} exp={u['expanded']:>4} | "
                f"A*(h): len={a['path_length']:>2} cost={a['total_cost']:>2} exp={a['expanded']:>4}"
            )


if __name__ == "__main__":
    main()
