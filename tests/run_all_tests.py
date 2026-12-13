import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from Source.algorithms import bfs
from Source.engine import verify_solution
from Source.parser import load_puzzle
from Source.search_utils import SearchLimits
from Source.validator import ValidationError

TEST_SUITE: list[tuple[str, str]] = [
    ("tests/sample_spec.json", "SOLVED"),
    ("tests/easy_01.json", "SOLVED"),
    ("tests/easy_02.json", "SOLVED"),
    ("tests/easy_03.json", "SOLVED"),
    ("tests/easy_04.json", "SOLVED"),
    ("tests/medium_01.json", "SOLVED"),
    ("tests/medium_02.json", "SOLVED"),
    ("tests/medium_03.json", "SOLVED"),
    ("tests/medium_04.json", "SOLVED"),
    ("tests/hard_01.json", "SOLVED"),
    ("tests/hard_02.json", "SOLVED"),
    ("tests/hard_03.json", "SOLVED"),
    ("tests/hard_04.json", "SOLVED"),
    ("tests/unsolvable_01.json", "UNSOLVABLE"),
    ("tests/unsolvable_02.json", "UNSOLVABLE"),
    ("tests/invalid_01.json", "INVALID"),
    ("tests/invalid_02.json", "INVALID"),
]


def main() -> None:
    limits = SearchLimits(timeout_sec=30.0, max_memory_mb=512.0)
    passed = 0

    print(f"{'TEST CASE':<26} | {'EXPECTED':<11} | {'ACTUAL':<11} | {'STEPS':<5} | {'EXPANDED':<8} | {'RESULT'}")
    print("-" * 82)

    for rel_path, expected_status in TEST_SUITE:
        try:
            board, initial = load_puzzle(ROOT_DIR / rel_path)
        except ValidationError:
            actual_status = "INVALID"
            steps = 0
            expanded = 0
            verified = True
        else:
            res = bfs.solve(board, initial, cost_mode="uniform", limits=limits)
            actual_status = res.status
            steps = res.path_length
            expanded = res.expanded
            if actual_status == "SOLVED":
                verified, _ = verify_solution(board, initial, res.actions)
            else:
                verified = True

        ok = (actual_status == expected_status) and verified
        if ok:
            passed += 1
        tag = "PASS" if ok else "FAIL"
        print(
            f"{rel_path:<26} | {expected_status:<11} | {actual_status:<11} | "
            f"{steps:<5} | {expanded:<8} | {tag}"
        )

    print("-" * 82)
    print(f"Summary: {passed}/{len(TEST_SUITE)} tests passed.")
    if passed != len(TEST_SUITE):
        sys.exit(1)


if __name__ == "__main__":
    main()