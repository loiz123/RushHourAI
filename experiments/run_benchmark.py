import csv
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import matplotlib.pyplot as plt

from Source.algorithms import astar, bfs, dfs, ucs
from Source.engine import verify_solution
from Source.parser import load_puzzle
from Source.search_utils import SearchLimits

TEST_FILES = [
    "tests/easy_01.json",
    "tests/easy_02.json",
    "tests/easy_03.json",
    "tests/easy_04.json",
    "tests/medium_01.json",
    "tests/medium_02.json",
    "tests/medium_03.json",
    "tests/medium_04.json",
    "tests/hard_01.json",
    "tests/hard_02.json",
    "tests/hard_03.json",
    "tests/hard_04.json",
]

ALGORITHMS = [
    ("BFS", "uniform", lambda b, s, l: bfs.solve(b, s, cost_mode="uniform", limits=l)),
    ("DFS", "uniform", lambda b, s, l: dfs.solve(b, s, cost_mode="uniform", limits=l)),
    ("UCS_uniform", "uniform", lambda b, s, l: ucs.solve(b, s, cost_mode="uniform", limits=l)),
    ("UCS_distance", "distance", lambda b, s, l: ucs.solve(b, s, cost_mode="distance", limits=l)),
    ("UCS_length", "vehicle_length", lambda b, s, l: ucs.solve(b, s, cost_mode="vehicle_length", limits=l)),
    ("ASTAR_uniform", "uniform", lambda b, s, l: astar.solve(b, s, cost_mode="uniform", limits=l)),
    ("ASTAR_distance", "distance", lambda b, s, l: astar.solve(b, s, cost_mode="distance", limits=l)),
    ("ASTAR_length", "vehicle_length", lambda b, s, l: astar.solve(b, s, cost_mode="vehicle_length", limits=l)),
]


def generate_charts(rows: list[dict], out_dir: Path) -> None:
    core_algos = ["BFS", "DFS", "UCS_uniform", "ASTAR_uniform"]
    difficulties = ["easy", "medium", "hard"]

    metrics = [
        ("runtime_ms", "Thời gian chạy trung bình (ms)", "So sánh thời gian thực thi (Runtime)", "chart_runtime.png"),
        ("expanded", "Số trạng thái mở rộng trung bình (Nodes)", "So sánh số nút mở rộng (Expanded States)", "chart_expanded.png"),
        ("peak_memory_mb", "Bộ nhớ đỉnh trung bình (MB)", "So sánh bộ nhớ tiêu thụ (Peak Memory)", "chart_memory.png"),
    ]

    for key, ylabel, title, filename in metrics:
        fig, ax = plt.subplots(figsize=(8, 5))
        x = range(len(difficulties))
        width = 0.18

        for idx, algo in enumerate(core_algos):
            means = []
            for diff in difficulties:
                vals = [
                    r[key]
                    for r in rows
                    if r["algorithm"] == algo and r["difficulty"] == diff and r["status"] == "SOLVED"
                ]
                means.append(sum(vals) / len(vals) if vals else 0.0)
            offset = (idx - 1.5) * width
            ax.bar([i + offset for i in x], means, width, label=algo)

        ax.set_xticks(list(x))
        ax.set_xticklabels(["Easy (4 tests)", "Medium (4 tests)", "Hard (4 tests)"])
        ax.set_ylabel(ylabel)
        ax.set_title(title)
        ax.legend()
        ax.grid(axis="y", linestyle="--", alpha=0.5)
        plt.tight_layout()
        plt.savefig(out_dir / filename, dpi=200)
        plt.close(fig)


def main() -> None:
    out_dir = ROOT_DIR / "outputs"
    out_dir.mkdir(exist_ok=True)
    limits = SearchLimits(timeout_sec=30.0, max_memory_mb=512.0)

    rows: list[dict] = []
    print(f"{'TEST':<14} | {'ALGO':<14} | {'STATUS':<8} | {'STEPS':<5} | {'COST':<5} | {'EXPANDED':<8} | {'TIME(ms)':<9} | {'MEM(MB)'}")
    print("-" * 88)

    for rel_path in TEST_FILES:
        test_name = Path(rel_path).stem
        difficulty = test_name.split("_")[0]
        board, initial = load_puzzle(ROOT_DIR / rel_path)

        for algo_name, cost_mode, runner in ALGORITHMS:
            res = runner(board, initial, limits)
            verified = False
            if res.status == "SOLVED":
                verified, _ = verify_solution(board, initial, res.actions)

            row = {
                "test": test_name,
                "difficulty": difficulty,
                "algorithm": algo_name,
                "cost_mode": cost_mode,
                "status": res.status,
                "verified": verified,
                "steps": res.path_length,
                "total_cost": res.total_cost,
                "expanded": res.expanded,
                "generated": res.generated,
                "runtime_ms": round(res.runtime_ms, 3),
                "peak_memory_mb": round(res.peak_memory_mb, 4),
            }
            rows.append(row)
            print(
                f"{test_name:<14} | {algo_name:<14} | {res.status:<8} | {res.path_length:<5} | "
                f"{res.total_cost:<5} | {res.expanded:<8} | {row['runtime_ms']:<9} | {row['peak_memory_mb']}"
            )

    csv_path = out_dir / "benchmark_results.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    json_path = out_dir / "benchmark_results.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2, ensure_ascii=False)

    generate_charts(rows, out_dir)
    print("-" * 88)
    print(f"Saved CSV:    {csv_path}")
    print(f"Saved JSON:   {json_path}")
    print(f"Saved Charts: {out_dir / 'chart_runtime.png'}, chart_expanded.png, chart_memory.png")


if __name__ == "__main__":
    main()