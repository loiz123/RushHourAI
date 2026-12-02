import copy
import unittest
from pathlib import Path

from Source.engine import Action, actions, is_goal, result, verify_solution
from Source.parser import load_puzzle, parse_puzzle
from Source.validator import ValidationError

SAMPLE_DATA = {
    "size": 6,
    "target": "X",
    "exit": {"edge": "right", "row": 2},
    "vehicles": [
        {"id": "X", "orientation": "H", "row": 2, "col": 0, "length": 2},
        {"id": "B", "orientation": "V", "row": 1, "col": 2, "length": 2},
    ],
}


class TestRushHourWeek1(unittest.TestCase):
    def test_week1_milestone_spec_example(self) -> None:
        sample_path = Path(__file__).parent / "sample_spec.json"
        board, s0 = load_puzzle(sample_path)
        s0_snapshot = copy.deepcopy(s0)

        # Action 1: B slides from row 1 to row 3
        a1 = Action("B", "SLIDE", 3, 2, steps=2)
        self.assertIn(a1, actions(board, s0))
        s1 = result(board, s0, a1)
        self.assertEqual(s0, s0_snapshot)  # Original state untouched
        self.assertFalse(is_goal(s1))

        # Action 2: X slides from col 0 to col 4 (multi-cell slide)
        a2 = Action("X", "SLIDE", 2, 4, steps=4)
        self.assertIn(a2, actions(board, s1))
        s2 = result(board, s1, a2)
        self.assertFalse(is_goal(s2))

        # Action 3: X executes EXIT
        a3 = Action("X", "EXIT", 2, 6, steps=1)
        self.assertIn(a3, actions(board, s2))
        s3 = result(board, s2, a3)
        self.assertTrue(is_goal(s3))
        self.assertEqual(actions(board, s3), [])

        ok, msg = verify_solution(board, s0, [a1, a2, a3])
        self.assertTrue(ok, msg)

    def test_canonical_id_order_and_hashing(self) -> None:
        reversed_data = copy.deepcopy(SAMPLE_DATA)
        reversed_data["vehicles"].reverse()

        b1, s1 = parse_puzzle(SAMPLE_DATA)
        b2, s2 = parse_puzzle(reversed_data)

        self.assertEqual([v.id for v in b1.vehicles], ["B", "X"])
        self.assertEqual(b1, b2)
        self.assertEqual(s1, s2)
        self.assertEqual(hash(s1), hash(s2))
        self.assertEqual(s1.canonical_key(), s2.canonical_key())
        self.assertEqual(actions(b1, s1), actions(b2, s2))

    def test_tie_breaking_order_and_exit_guard(self) -> None:
        board, s0 = parse_puzzle(SAMPLE_DATA)
        acts = actions(board, s0)

        # Must be strictly ordered by (vehicle_id, to_row, to_col)
        keys = [a.tie_break_key for a in acts]
        self.assertEqual(keys, sorted(keys))

        # X is at col 0 (blocked by B at col 2), so X cannot move or EXIT yet
        self.assertEqual(
            acts,
            [
                Action("B", "SLIDE", 0, 2, steps=1),
                Action("B", "SLIDE", 2, 2, steps=1),
                Action("B", "SLIDE", 3, 2, steps=2),
                Action("B", "SLIDE", 4, 2, steps=3),
            ],
        )

    def test_7x7_board_supported(self) -> None:
        data = {
            "size": 7,
            "target": "X",
            "exit": {"edge": "right", "row": 3},
            "vehicles": [
                {"id": "X", "orientation": "H", "row": 3, "col": 5, "length": 2},
                {"id": "T", "orientation": "V", "row": 0, "col": 0, "length": 3},
            ],
        }
        board, s0 = parse_puzzle(data)
        exit_act = Action("X", "EXIT", 3, 7, steps=1)
        self.assertIn(exit_act, actions(board, s0))
        self.assertTrue(is_goal(result(board, s0, exit_act)))

    def test_invalid_inputs_raise_validation_error(self) -> None:
        invalid_cases: list[tuple[str, object]] = [
            ("missing_key", {"size": 6, "target": "X", "vehicles": []}),
            ("bad_size", {**SAMPLE_DATA, "size": 5}),
            ("bool_size", {**SAMPLE_DATA, "size": True}),
            (
                "duplicate_id",
                {
                    **SAMPLE_DATA,
                    "vehicles": [
                        {"id": "X", "orientation": "H", "row": 2, "col": 0, "length": 2},
                        {"id": "X", "orientation": "V", "row": 0, "col": 3, "length": 2},
                    ],
                },
            ),
            (
                "overlap",
                {
                    **SAMPLE_DATA,
                    "vehicles": [
                        {"id": "X", "orientation": "H", "row": 2, "col": 0, "length": 2},
                        {"id": "B", "orientation": "V", "row": 1, "col": 1, "length": 2},
                    ],
                },
            ),
            (
                "out_of_bounds",
                {
                    **SAMPLE_DATA,
                    "vehicles": [
                        {"id": "X", "orientation": "H", "row": 2, "col": 5, "length": 2},
                    ],
                },
            ),
            (
                "target_wrong_row",
                {
                    **SAMPLE_DATA,
                    "vehicles": [
                        {"id": "X", "orientation": "H", "row": 1, "col": 0, "length": 2},
                    ],
                },
            ),
            (
                "target_vertical",
                {
                    **SAMPLE_DATA,
                    "vehicles": [
                        {"id": "X", "orientation": "V", "row": 2, "col": 0, "length": 2},
                    ],
                },
            ),
            (
                "bad_length",
                {
                    **SAMPLE_DATA,
                    "vehicles": [
                        {"id": "X", "orientation": "H", "row": 2, "col": 0, "length": 4},
                    ],
                },
            ),
            (
                "missing_target_vehicle",
                {
                    **SAMPLE_DATA,
                    "vehicles": [
                        {"id": "B", "orientation": "V", "row": 1, "col": 2, "length": 2},
                    ],
                },
            ),
        ]

        for name, payload in invalid_cases:
            with self.subTest(case=name):
                with self.assertRaises(ValidationError):
                    parse_puzzle(payload)

    def test_load_missing_file_raises_validation_error(self) -> None:
        with self.assertRaises(ValidationError):
            load_puzzle("does_not_exist.json")


if __name__ == "__main__":
    unittest.main()
