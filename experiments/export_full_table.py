"""Generate full markdown tables (all 7 metrics) from experiments/results.csv."""

from __future__ import annotations

import csv
from pathlib import Path

EXP_DIR = Path(__file__).resolve().parent
CSV_PATH = EXP_DIR / "results.csv"
OUT_PATH = EXP_DIR / "full_results_table.md"

CASE_ORDER = [
    "sample_spec.json",
    "easy_01.json",
    "easy_02.json",
    "easy_03.json",
    "easy_04.json",
    "medium_01.json",
    "medium_02.json",
    "medium_03.json",
    "medium_04.json",
    "hard_01.json",
    "hard_02.json",
    "hard_03.json",
    "hard_04.json",
    "unsolvable_01.json",
    "unsolvable_02.json",
]

ALGO_ORDER = [
    ("BFS", "BFS"),
    ("DFS", "DFS"),
    ("UCS", "UCS"),
    ("ASTAR_H", "A*(h)"),
    ("ASTAR_H0", "A*(h=0)"),
]

COST_MODES = ("uniform", "distance", "vehicle_length")


def main() -> None:
    with CSV_PATH.open("r", encoding="utf-8", newline="") as f:
        rows = {(r["test_case"], r["algo"], r["cost_mode"]): r for r in csv.DictReader(f)}

    lines: list[str] = [
        "# Bảng kết quả thực nghiệm đầy đủ (7 chỉ số) — Sinh tự động từ `experiments/results.csv`",
        "",
        "Gồm 15 bộ test hợp lệ (`sample_spec`, `easy_01..04`, `medium_01..04`, `hard_01..04`, `unsolvable_01..02`) × 5 cấu hình thuật toán (`BFS`, `DFS`, `UCS`, `A*(h)`, `A*(h=0)`) × 3 chế độ chi phí (`uniform`, `distance`, `vehicle_length`) = **225 lượt chạy**.",
        "",
    ]

    for cm in COST_MODES:
        lines.extend(
            [
                f"## Chế độ chi phí: `{cm}` (75 lượt chạy)",
                "",
                "| Test case | Thuật toán | Status | Expanded | Generated | Độ dài (`path_length`) | Chi phí (`total_cost`) | Thời gian (`runtime_ms`) | Bộ nhớ đỉnh (`peak_memory_mb`) |",
                "| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for tc in CASE_ORDER:
            for algo_key, algo_label in ALGO_ORDER:
                r = rows[(tc, algo_key, cm)]
                rt = f"{float(r['runtime_ms']):.2f}"
                mem = f"{float(r['peak_memory_mb']):.4f}"
                lines.append(
                    f"| `{tc}` | {algo_label} | {r['status']} | {r['expanded']} | {r['generated']} | "
                    f"{r['path_length']} | {r['total_cost']} | {rt} | {mem} |"
                )
        lines.append("")

    OUT_PATH.write_text("\n".join(lines), encoding="utf-8")

    # Print verification stats for report accuracy
    print(f"Wrote {OUT_PATH} ({len(lines)} lines).")
    print("\n--- A*(h) vs UCS/BFS expanded reduction (uniform, solvable) ---")
    for tc in CASE_ORDER:
        u = rows[(tc, "UCS", "uniform")]
        a = rows[(tc, "ASTAR_H", "uniform")]
        if u["status"] != "SOLVED":
            continue
        u_exp, a_exp = int(u["expanded"]), int(a["expanded"])
        pct = (1.0 - a_exp / u_exp) * 100.0 if u_exp > 0 else 0.0
        print(f"{tc:<18} UCS={u_exp:>5}  A*(h)={a_exp:>5}  reduction={pct:5.1f}%")

    print("\n--- DFS vs Optimal (uniform, solvable) ---")
    opt_cnt = 0
    cap80_cnt = 0
    for tc in CASE_ORDER:
        d = rows[(tc, "DFS", "uniform")]
        u = rows[(tc, "UCS", "uniform")]
        if u["status"] != "SOLVED":
            continue
        is_opt = int(d["path_length"]) == int(u["path_length"])
        is_80 = int(d["path_length"]) == 80
        opt_cnt += int(is_opt)
        cap80_cnt += int(is_80)
        print(f"{tc:<18} DFS_len={d['path_length']:>3}  OPT_len={u['path_length']:>3}  opt={is_opt}  hit80={is_80}")
    print(f"Summary: optimal={opt_cnt}/13, hit_80={cap80_cnt}/13")


if __name__ == "__main__":
    main()
