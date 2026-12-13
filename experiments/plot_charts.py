"""Generate PNG comparison charts from experiments/results.csv using Pillow."""

from __future__ import annotations

import csv
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

EXP_DIR = Path(__file__).resolve().parent
CSV_PATH = EXP_DIR / "results.csv"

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
]

PALETTE = {
    "BFS": (37, 99, 235),       # blue
    "UCS": (14, 165, 233),      # sky
    "ASTAR_H": (22, 163, 74),   # green
    "ASTAR_H0": (147, 51, 234), # purple
    "DFS": (239, 68, 68),       # red
    "uniform": (37, 99, 235),
    "distance": (245, 158, 11),
    "vehicle_length": (22, 163, 74),
}


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        ["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"]
        if bold
        else ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"]
    )
    for name in candidates:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def load_rows() -> dict[tuple[str, str, str], dict[str, str]]:
    with CSV_PATH.open("r", encoding="utf-8", newline="") as f:
        return {(r["test_case"], r["algo"], r["cost_mode"]): r for r in csv.DictReader(f)}


def short_label(name: str) -> str:
    return name.replace(".json", "").replace("sample_spec", "sample")


def nice_ceil(val: float) -> float:
    if val <= 0:
        return 1.0
    exp = math.floor(math.log10(val))
    base = 10 ** exp
    for m in (1, 2, 2.5, 5, 10):
        if m * base >= val:
            return m * base
    return 10 * base


def draw_grouped_bar_chart(
    out_path: Path,
    title: str,
    ylabel: str,
    cases: list[str],
    series: list[tuple[str, str, list[float]]],
    value_fmt: str = "{:.0f}",
) -> None:
    width, height = 1400, 720
    margin_l, margin_r, margin_t, margin_b = 100, 40, 110, 125
    plot_w = width - margin_l - margin_r
    plot_h = height - margin_t - margin_b

    img = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    f_title = load_font(24, bold=True)
    f_label = load_font(15, bold=True)
    f_tick = load_font(13)
    f_small = load_font(11)

    # Title
    draw.text((margin_l, 22), title, fill=(15, 23, 42), font=f_title)

    # Legend
    lx = margin_l
    ly = 66
    for key, label, _ in series:
        color = PALETTE.get(key, (100, 116, 139))
        draw.rectangle([lx, ly + 2, lx + 16, ly + 18], fill=color)
        draw.text((lx + 22, ly), label, fill=(30, 41, 59), font=f_tick)
        bbox = draw.textbbox((0, 0), label, font=f_tick)
        lx += 36 + (bbox[2] - bbox[0])

    max_val = max((v for _, _, vals in series for v in vals), default=1.0)
    y_max = nice_ceil(max_val * 1.1)

    # Horizontal gridlines & Y ticks
    ticks = 5
    for i in range(ticks + 1):
        frac = i / ticks
        y = margin_t + plot_h - int(frac * plot_h)
        y_val = y_max * frac
        draw.line([(margin_l, y), (width - margin_r, y)], fill=(226, 232, 240), width=1)
        txt = value_fmt.format(y_val)
        bbox = draw.textbbox((0, 0), txt, font=f_tick)
        draw.text((margin_l - 10 - (bbox[2] - bbox[0]), y - 8), txt, fill=(71, 85, 105), font=f_tick)

    # Axes
    draw.line([(margin_l, margin_t), (margin_l, margin_t + plot_h)], fill=(51, 65, 85), width=2)
    draw.line([(margin_l, margin_t + plot_h), (width - margin_r, margin_t + plot_h)], fill=(51, 65, 85), width=2)
    draw.text((14, margin_t - 26), ylabel, fill=(51, 65, 85), font=f_label)

    # Bars
    n_groups = len(cases)
    n_series = len(series)
    group_w = plot_w / n_groups
    usable_w = group_w * 0.78
    bar_w = max(4, usable_w / n_series)

    for gi, case in enumerate(cases):
        gx0 = margin_l + gi * group_w + (group_w - usable_w) / 2
        for si, (key, _, vals) in enumerate(series):
            v = vals[gi]
            bh = int((v / y_max) * plot_h) if y_max > 0 else 0
            x0 = int(gx0 + si * bar_w)
            x1 = int(gx0 + (si + 1) * bar_w) - 1
            y1 = margin_t + plot_h
            y0 = y1 - bh
            draw.rectangle([x0, y0, max(x0 + 1, x1), y1], fill=PALETTE.get(key, (100, 116, 139)))

        # X-axis label (staggered 2 rows to prevent overlap)
        lbl = short_label(case)
        bbox = draw.textbbox((0, 0), lbl, font=f_tick)
        lw = bbox[2] - bbox[0]
        cx = int(margin_l + (gi + 0.5) * group_w - lw / 2)
        cy = margin_t + plot_h + (12 if gi % 2 == 0 else 34)
        draw.text((cx, cy), lbl, fill=(30, 41, 59), font=f_tick)

    draw.text((margin_l, height - 28), "Source: experiments/results.csv (RushHourAI benchmark)", fill=(100, 116, 139), font=f_small)
    img.save(out_path)


def main() -> None:
    rows = load_rows()
    cases = [c for c in CASE_ORDER if (c, "BFS", "uniform") in rows]

    # 1. Expanded nodes (uniform)
    draw_grouped_bar_chart(
        EXP_DIR / "chart_expanded_uniform.png",
        "Expanded Nodes Comparison (cost_mode = uniform)",
        "Expanded nodes",
        cases,
        [
            ("BFS", "BFS", [float(rows[(c, "BFS", "uniform")]["expanded"]) for c in cases]),
            ("UCS", "UCS", [float(rows[(c, "UCS", "uniform")]["expanded"]) for c in cases]),
            ("ASTAR_H", "A*(h)", [float(rows[(c, "ASTAR_H", "uniform")]["expanded"]) for c in cases]),
            ("ASTAR_H0", "A*(h=0)", [float(rows[(c, "ASTAR_H0", "uniform")]["expanded"]) for c in cases]),
            ("DFS", "DFS", [float(rows[(c, "DFS", "uniform")]["expanded"]) for c in cases]),
        ],
    )

    # 2. Runtime ms (uniform)
    draw_grouped_bar_chart(
        EXP_DIR / "chart_runtime_uniform.png",
        "Runtime Comparison in Milliseconds (cost_mode = uniform)",
        "Runtime (ms)",
        cases,
        [
            ("BFS", "BFS", [float(rows[(c, "BFS", "uniform")]["runtime_ms"]) for c in cases]),
            ("UCS", "UCS", [float(rows[(c, "UCS", "uniform")]["runtime_ms"]) for c in cases]),
            ("ASTAR_H", "A*(h)", [float(rows[(c, "ASTAR_H", "uniform")]["runtime_ms"]) for c in cases]),
            ("ASTAR_H0", "A*(h=0)", [float(rows[(c, "ASTAR_H0", "uniform")]["runtime_ms"]) for c in cases]),
            ("DFS", "DFS", [float(rows[(c, "DFS", "uniform")]["runtime_ms"]) for c in cases]),
        ],
        value_fmt="{:.1f}",
    )

    # 3. Solution length in steps (uniform: Optimal vs DFS)
    draw_grouped_bar_chart(
        EXP_DIR / "chart_total_cost_uniform.png",
        "Solution Length (Steps): Optimal (BFS/UCS/A*) vs DFS (uniform)",
        "Steps (path_length)",
        cases,
        [
            ("BFS", "BFS", [float(rows[(c, "BFS", "uniform")]["path_length"]) for c in cases]),
            ("UCS", "UCS", [float(rows[(c, "UCS", "uniform")]["path_length"]) for c in cases]),
            ("ASTAR_H", "A*(h)", [float(rows[(c, "ASTAR_H", "uniform")]["path_length"]) for c in cases]),
            ("DFS", "DFS", [float(rows[(c, "DFS", "uniform")]["path_length"]) for c in cases]),
        ],
    )

    # 4. UCS optimal total_cost across 3 cost modes
    draw_grouped_bar_chart(
        EXP_DIR / "chart_cost_modes_ucs.png",
        "Optimal Total Cost Across Cost Modes (UCS / A*)",
        "Total cost",
        cases,
        [
            ("uniform", "uniform", [float(rows[(c, "UCS", "uniform")]["total_cost"]) for c in cases]),
            ("distance", "distance", [float(rows[(c, "UCS", "distance")]["total_cost"]) for c in cases]),
            ("vehicle_length", "vehicle_length", [float(rows[(c, "UCS", "vehicle_length")]["total_cost"]) for c in cases]),
        ],
    )
    print("Generated 4 PNG charts in experiments/.")


if __name__ == "__main__":
    main()
