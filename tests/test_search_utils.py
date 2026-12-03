import unittest

from Source.engine import Action, result
from Source.parser import parse_puzzle
from Source.search_utils import (
    ResourceTracker,
    SearchLimits,
    SearchResult,
    action_cost,
    reconstruct_path,
)

SAMPLE = {
    "size": 6,
    "target": "X",
    "exit": {"edge": "right", "row": 2},
    "vehicles": [
        {"id": "X", "orientation": "H", "row": 2, "col": 0, "length": 2},
        {"id": "B", "orientation": "V", "row": 1, "col": 2, "length": 2},
    ],
}


class TestSearchUtils(unittest.TestCase):
    def test_action_cost_modes(self) -> None:
        board, _s0 = parse_puzzle(SAMPLE)
        slide = Action("B", "SLIDE", 3, 2, steps=2)
        exit_act = Action("X", "EXIT", 2, 6, steps=1)

        self.assertEqual(action_cost(board, slide, "uniform"), 1)
        self.assertEqual(action_cost(board, slide, "distance"), 2)
        self.assertEqual(action_cost(board, slide, "vehicle_length"), 2)
        self.assertEqual(action_cost(board, exit_act, "distance"), 1)
        with self.assertRaises(ValueError):
            action_cost(board, slide, "unknown")

    def test_reconstruct_path_and_result_dict(self) -> None:
        board, s0 = parse_puzzle(SAMPLE)
        a1 = Action("B", "SLIDE", 3, 2, steps=2)
        a2 = Action("X", "SLIDE", 2, 4, steps=4)
        a3 = Action("X", "EXIT", 2, 6, steps=1)
        s1 = result(board, s0, a1)
        s2 = result(board, s1, a2)
        s3 = result(board, s2, a3)

        parents = {s0: (None, None), s1: (s0, a1), s2: (s1, a2), s3: (s2, a3)}
        path = reconstruct_path(parents, s3)
        self.assertEqual(path, [a1, a2, a3])

        payload = SearchResult(status="SOLVED", actions=path, total_cost=3, path_length=3).to_dict()
        for key in (
            "status", "actions", "total_cost", "path_length",
            "expanded", "generated", "runtime_ms", "peak_memory_mb", "cost_mode",
        ):
            self.assertIn(key, payload)

    def test_resource_tracker_timeout(self) -> None:
        with ResourceTracker(SearchLimits(timeout_sec=-1.0)) as tracker:
            self.assertEqual(tracker.check_limits(), "TIMEOUT")


if __name__ == "__main__":
    unittest.main()
