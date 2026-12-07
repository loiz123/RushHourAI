import argparse
import json
import os
from pathlib import Path

from Source.algorithms import astar, bfs, dfs, ucs
from Source.engine import verify_solution
from Source.parser import load_puzzle
from Source.search_utils import SearchLimits, SearchResult
from Source.validator import ValidationError

ALGO_MAP = {
    "BFS": bfs,
    "DFS": dfs,
    "UCS": ucs,
    "ASTAR": astar,
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Rush Hour Puzzle Solver CLI")
    parser.add_argument(
        "--input", "-i", required=True, help="Đường dẫn file test JSON (vd: tests/easy_01.json)"
    )
    parser.add_argument(
        "--algo", "-a", required=True, choices=["BFS", "DFS", "UCS", "ASTAR"], help="Thuật toán tìm kiếm"
    )
    parser.add_argument(
        "--cost-mode",
        "-c",
        default="uniform",
        choices=["uniform", "distance", "vehicle_length"],
        help="Mô hình chi phí (mặc định: uniform)",
    )
    parser.add_argument(
        "--no-heuristic",
        action="store_true",
        help="Tắt heuristic cho A* (chạy với h = 0 để đối chứng)",
    )
    parser.add_argument("--output", "-o", default=None, help="Đường dẫn file JSON xuất kết quả")
    parser.add_argument("--timeout", "-t", type=float, default=30.0, help="Giới hạn thời gian (giây)")
    parser.add_argument("--mem-limit", "-m", type=float, default=512.0, help="Giới hạn RAM (MB)")
    parser.add_argument("--max-depth", "-d", type=int, default=80, help="Giới hạn độ sâu cho DFS")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    # 1. Đọc & kiểm tra tính hợp lệ của bàn cờ đầu vào
    try:
        board, initial = load_puzzle(args.input)
    except ValidationError as exc:
        invalid_res = SearchResult(
            status="INVALID",
            cost_mode=args.cost_mode,
            error=str(exc),
        )
        payload = build_output_payload(args.input, args.algo, invalid_res, verified=False, verify_msg=str(exc))
        save_and_print(payload, args.input, args.algo, args.output)
        return

    # 2. Thiết lập giới hạn tài nguyên & chạy thuật toán
    limits = SearchLimits(
        timeout_sec=args.timeout,
        max_memory_mb=args.mem_limit,
        max_depth=args.max_depth,
    )
    solver_module = ALGO_MAP[args.algo]

    if args.algo == "ASTAR":
        search_res = solver_module.solve(
            board,
            initial,
            cost_mode=args.cost_mode,
            limits=limits,
            use_heuristic=not args.no_heuristic,
        )
    else:
        search_res = solver_module.solve(
            board,
            initial,
            cost_mode=args.cost_mode,
            limits=limits,
        )

    # 3. Chạy Checker xác minh lời giải nếu trạng thái là SOLVED
    verified = False
    verify_msg = "N/A"
    if search_res.status == "SOLVED":
        verified, verify_msg = verify_solution(board, initial, search_res.actions)
        if not verified:
            search_res.status = "INVALID_SOLUTION"
            search_res.error = verify_msg

    payload = build_output_payload(args.input, args.algo, search_res, verified=verified, verify_msg=verify_msg)
    save_and_print(payload, args.input, args.algo, args.output)


def build_output_payload(
    input_path: str, algo: str, search_res: SearchResult, verified: bool, verify_msg: str
) -> dict[str, object]:
    payload: dict[str, object] = {
        "test_case": os.path.basename(input_path),
        "algorithm": algo,
    }
    payload.update(search_res.to_dict())
    payload["verified"] = verified
    payload["verify_message"] = verify_msg
    return payload


def save_and_print(payload: dict[str, object], input_path: str, algo: str, output_path: str | None) -> None:
    if output_path is None:
        os.makedirs("outputs", exist_ok=True)
        base_name = Path(input_path).stem
        output_path = os.path.join("outputs", f"{base_name}_{algo}.json")

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)

    print(
        f"[{payload['algorithm']}] {payload['test_case']} -> {payload['status']} | "
        f"Steps: {payload['path_length']} | Cost: {payload['total_cost']} | "
        f"Expanded: {payload['expanded']} | Time: {payload['runtime_ms']} ms | "
        f"RAM: {payload['peak_memory_mb']} MB | Verified: {payload['verified']}"
    )
    print(f"Saved output to: {output_path}")


if __name__ == "__main__":
    main()