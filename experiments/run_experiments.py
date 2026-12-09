"""Automated experiment & verification runner for RushHourAI."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from Source.algorithms import astar, bfs, dfs, ucs
from Source.engine import verify_solution
from Source.parser import load_puzzle
from Source.search_utils import SearchLimits, SearchResult
from Source.validator import ValidationError

COST_MODES = ("uniform", "distance", "vehicle_length")

SOLVER_CONFIGS = (
    ("BFS", lambda b, s, cm, lim: bfs.solve(b, s, cost_mode=cm, limits=lim)),
    ("DFS", lambda b, s, cm, lim: dfs.solve(b, s, cost_mode=cm, limits=lim)),
    ("UCS", lambda b, s, cm, lim: ucs.solve(b, s, cost_mode=cm, limits=lim)),
    (
        "ASTAR_H",
        lambda b, s, cm, lim: astar.solve(
            b, s, cost_mode=cm, limits=lim, use_heuristic=True
        ),
    ),
    (
        "ASTAR_H0",
        lambda b, s, cm, lim: astar.solve(
            b, s, cost_mode=cm, limits=lim, use_heuristic=False
        ),
    ),
)

CSV_FIELDS = (
    "test_case",
    "algo",
    "cost_mode",
    "status",
    "path_length",
    "total_cost",
    "expanded",
    "generated",
    "runtime_ms",
    "peak_memory_mb",
    "verified",
)


def discover_test_files(tests_dir: Path) -> list[Path]:
    """Return sorted puzzle JSON files, excluding expected-result manifests."""
    return sorted(
        p for p in tests_dir.glob("*.json") if not p.name.startswith("expected_")
    )


def run_single(
    board,
    initial,
    algo_name: str,
    solver_fn,
    cost_mode: str,
    limits: SearchLimits,
) -> tuple[dict[str, object], str | None]:
    """Run one solver configuration, verify its solution, and return a CSV row."""
    res: SearchResult = solver_fn(board, initial, cost_mode, limits)
    status = res.status
    verified = False

    if status == "SOLVED":
        verified, verify_msg = verify_solution(board, initial, res.actions)
        if not verified:
            status = "INVALID_SOLUTION"
            res.error = verify_msg

    row = {
        "test_case": "",
        "algo": algo_name,
        "cost_mode": cost_mode,
        "status": status,
        "path_length": res.path_length,
        "total_cost": res.total_cost,
        "expanded": res.expanded,
        "generated": res.generated,
        "runtime_ms": res.runtime_ms,
        "peak_memory_mb": res.peak_memory_mb,
        "verified": verified,
    }
    return row, res.error


def write_csv(rows: list[dict[str, object]], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def _index_rows(rows: list[dict[str, object]]) -> dict[tuple[str, str, str], dict]:
    return {(r["test_case"], r["algo"], r["cost_mode"]): r for r in rows}


def build_verification_notes(
    valid_cases: list[str],
    invalid_cases: list[tuple[str, str]],
    rows: list[dict[str, object]],
    errors: dict[tuple[str, str, str], str | None],
) -> str:
    """Generate markdown verification notes comparing BFS, UCS, A*(h), A*(h=0), and DFS."""
    idx = _index_rows(rows)
    lines: list[str] = [
        "# Kết quả đối chiếu & kiểm chứng thuật toán (N2)",
        "",
        f"- **Số file test hợp lệ đã chạy:** {len(valid_cases)} ({', '.join(valid_cases) if valid_cases else 'Không có'})",
        f"- **Số file test INVALID bỏ qua khi chạy solver:** {len(invalid_cases)}",
        "",
    ]

    if invalid_cases:
        lines.append("Các file `INVALID`:")
        for name, msg in invalid_cases:
            lines.append(f"- `{name}`: {msg}")
        lines.append("")

    # 1. BFS vs UCS (uniform)
    lines.extend(
        [
            "## 1. Đối chiếu `BFS ≡ UCS` (`cost_mode = uniform`)",
            "",
            "| Test case | BFS status | BFS len/cost | UCS status | UCS len/cost | Khớp tối ưu |",
            "| :--- | :--- | :--- | :--- | :--- | :--- |",
        ]
    )
    bfs_ucs_all_match = True
    for tc in valid_cases:
        b = idx[(tc, "BFS", "uniform")]
        u = idx[(tc, "UCS", "uniform")]
        match = (
            b["status"] == u["status"]
            and b["path_length"] == u["path_length"]
            and b["total_cost"] == u["total_cost"]
        )
        if not match:
            bfs_ucs_all_match = False
        lines.append(
            f"| `{tc}` | {b['status']} | {b['path_length']} / {b['total_cost']} | "
            f"{u['status']} | {u['path_length']} / {u['total_cost']} | {'Đạt' if match else 'Lệch'} |"
        )
    lines.append("")
    lines.append(
        f"**Kết luận:** {'BFS và UCS (uniform) cho cùng độ dài và tổng chi phí tối ưu trên toàn bộ test.' if bfs_ucs_all_match else 'Có sự khác biệt giữa BFS và UCS, cần kiểm tra lại.'}"
    )
    lines.append("")

    # 2. A*(h) vs A*(h=0) vs UCS
    lines.extend(
        [
            "## 2. So sánh `A*(h)` vs `A*(h=0)` vs `UCS`",
            "",
            "| Test case | Cost mode | UCS cost (exp/gen) | A*(h=0) cost (exp/gen) | A*(h) cost (exp/gen) | Admissible & Giảm mở rộng |",
            "| :--- | :--- | :--- | :--- | :--- | :--- |",
        ]
    )
    for tc in valid_cases:
        for cm in COST_MODES:
            u = idx[(tc, "UCS", cm)]
            a0 = idx[(tc, "ASTAR_H0", cm)]
            ah = idx[(tc, "ASTAR_H", cm)]
            same_opt = (
                u["status"] == a0["status"] == ah["status"]
                and u["total_cost"] == a0["total_cost"] == ah["total_cost"]
            )
            fewer_exp = ah["expanded"] <= a0["expanded"] and ah["expanded"] <= u["expanded"]
            note = "Tối ưu & <= expanded" if (same_opt and fewer_exp) else (
                "Tối ưu" if same_opt else "Lệch chi phí"
            )
            lines.append(
                f"| `{tc}` | `{cm}` | {u['total_cost']} ({u['expanded']}/{u['generated']}) | "
                f"{a0['total_cost']} ({a0['expanded']}/{a0['generated']}) | "
                f"{ah['total_cost']} ({ah['expanded']}/{ah['generated']}) | {note} |"
            )
    lines.append("")

    # 3. UCS across cost modes
    lines.extend(
        [
            "## 3. Phân tích `UCS` qua 3 chế độ chi phí",
            "",
            "| Test case | `uniform` (len/cost) | `distance` (len/cost) | `vehicle_length` (len/cost) |",
            "| :--- | :--- | :--- | :--- |",
        ]
    )
    for tc in valid_cases:
        u_uni = idx[(tc, "UCS", "uniform")]
        u_dist = idx[(tc, "UCS", "distance")]
        u_vlen = idx[(tc, "UCS", "vehicle_length")]
        lines.append(
            f"| `{tc}` | {u_uni['path_length']} / {u_uni['total_cost']} | "
            f"{u_dist['path_length']} / {u_dist['total_cost']} | "
            f"{u_vlen['path_length']} / {u_vlen['total_cost']} |"
        )
    lines.append("")

    # 4. DFS observations
    lines.extend(
        [
            "## 4. Nhận xét `DFS` (tính không tối ưu & giới hạn `max_depth`)",
            "",
            "| Test case | Cost mode | DFS status | DFS len/cost | Optimal cost (UCS) | Ghi chú |",
            "| :--- | :--- | :--- | :--- | :--- | :--- |",
        ]
    )
    for tc in valid_cases:
        d = idx[(tc, "DFS", "uniform")]
        u = idx[(tc, "UCS", "uniform")]
        err = errors.get((tc, "DFS", "uniform"))
        if d["status"] == "SOLVED" and u["status"] == "SOLVED":
            note = (
                "Bằng tối ưu"
                if d["total_cost"] == u["total_cost"]
                else f"Không tối ưu (+{d['total_cost'] - u['total_cost']})"
            )
        elif err:
            note = err
        else:
            note = d["status"]
        lines.append(
            f"| `{tc}` | `uniform` | {d['status']} | {d['path_length']} / {d['total_cost']} | "
            f"{u['total_cost']} | {note} |"
        )
    lines.append("")
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run all RushHourAI solvers across tests/*.json and export verification artifacts."
    )
    parser.add_argument("--tests-dir", default=str(ROOT_DIR / "tests"))
    parser.add_argument("--csv-out", default=str(ROOT_DIR / "experiments" / "results.csv"))
    parser.add_argument(
        "--notes-out",
        default=str(ROOT_DIR / "experiments" / "n2_verification_notes.md"),
    )
    parser.add_argument("--timeout", type=float, default=30.0)
    parser.add_argument("--mem-limit", type=float, default=512.0)
    parser.add_argument("--max-depth", type=int, default=80)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    tests_dir = Path(args.tests_dir)
    limits = SearchLimits(
        timeout_sec=args.timeout,
        max_memory_mb=args.mem_limit,
        max_depth=args.max_depth,
    )

    test_files = discover_test_files(tests_dir)
    valid_cases: list[str] = []
    invalid_cases: list[tuple[str, str]] = []
    rows: list[dict[str, object]] = []
    errors: dict[tuple[str, str, str], str | None] = {}

    for path in test_files:
        try:
            board, initial = load_puzzle(str(path))
        except ValidationError as exc:
            invalid_cases.append((path.name, str(exc)))
            continue

        valid_cases.append(path.name)
        for cm in COST_MODES:
            for algo_name, solver_fn in SOLVER_CONFIGS:
                row, err = run_single(board, initial, algo_name, solver_fn, cm, limits)
                row["test_case"] = path.name
                rows.append(row)
                errors[(path.name, algo_name, cm)] = err

    csv_out = Path(args.csv_out)
    notes_out = Path(args.notes_out)
    write_csv(rows, csv_out)
    notes_out.parent.mkdir(parents=True, exist_ok=True)
    notes_out.write_text(
        build_verification_notes(valid_cases, invalid_cases, rows, errors),
        encoding="utf-8",
    )

    unverified = [r for r in rows if r["status"] == "INVALID_SOLUTION"]
    print(f"Processed {len(valid_cases)} valid test(s), {len(invalid_cases)} invalid test(s).")
    print(f"Total solver runs: {len(rows)} | INVALID_SOLUTION count: {len(unverified)}")
    print(f"CSV saved to: {csv_out}")
    print(f"Notes saved to: {notes_out}")


if __name__ == "__main__":
    main()
