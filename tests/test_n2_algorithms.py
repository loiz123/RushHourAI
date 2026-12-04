import unittest
from pathlib import Path

from Source.algorithms import astar, dfs, ucs
from Source.algorithms.heuristic import blocking_cars_heuristic, zero_heuristic
from Source.engine import verify_solution
from Source.parser import load_puzzle, parse_puzzle
from Source.search_utils import SearchLimits
from Source.state import State

MEDIUM_PUZZLE = {
    "size": 6,
    "target": "X",
    "exit": {"edge": "right", "row": 2},
    "vehicles": [
        {"id": "X", "orientation": "H", "row": 2, "col": 0, "length": 2},
        {"id": "A", "orientation": "V", "row": 1, "col": 2, "length": 2},
        {"id": "B", "orientation": "H", "row": 3, "col": 1, "length": 2},
        {"id": "C", "orientation": "V", "row": 0, "col": 4, "length": 3},
        {"id": "D", "orientation": "H", "row": 0, "col": 0, "length": 2},
    ],
}

UNSOLVABLE_PUZZLE = {
    "size": 6,
    "target": "X",
    "exit": {"edge": "right", "row": 2},
    "vehicles": [
        {"id": "X", "orientation": "H", "row": 2, "col": 0, "length": 2},
        {"id": "B", "orientation": "V", "row": 0, "col": 2, "length": 3},
        {"id": "C", "orientation": "V", "row": 3, "col": 2, "length": 3},
    ],
}

COST_DIFF_PUZZLE = {
    "size": 6,
    "target": "X",
    "exit": {"edge": "right", "row": 2},
    "vehicles": [
        {"id": "X", "orientation": "H", "row": 2, "col": 3, "length": 2},
        {"id": "B", "orientation": "V", "row": 1, "col": 5, "length": 2},
        {"id": "C", "orientation": "H", "row": 0, "col": 4, "length": 2},
    ],
}


class TestN2Algorithms(unittest.TestCase):
    def test_heuristic_values_and_goal(self) -> None:
        sample_path = Path(__file__).parent / "sample_spec.json"
        board, s0 = load_puzzle(sample_path)
        self.assertEqual(blocking_cars_heuristic(board, s0), 2)
        self.assertEqual(zero_heuristic(board, s0), 0)

        goal_state = State(positions=s0.positions, exited=True)
        self.assertEqual(blocking_cars_heuristic(board, goal_state), 0)

        board_behind, s_behind = parse_puzzle(
            {
                "size": 6,
                "target": "X",
                "exit": {"edge": "right", "row": 2},
                "vehicles": [
                    {"id": "A", "orientation": "H", "row": 2, "col": 0, "length": 2},
                    {"id": "X", "orientation": "H", "row": 2, "col": 2, "length": 2},
                    {"id": "B", "orientation": "V", "row": 1, "col": 5, "length": 2},
                ],
            }
        )
        self.assertEqual(blocking_cars_heuristic(board_behind, s_behind), 2)

    def test_all_solvers_on_sample_spec(self) -> None:
        sample_path = Path(__file__).parent / "sample_spec.json"
        board, s0 = load_puzzle(sample_path)

        for solver in (dfs.solve, ucs.solve, astar.solve):
            res = solver(board, s0)
            self.assertEqual(res.status, "SOLVED")
            ok, msg = verify_solution(board, s0, res.actions)
            self.assertTrue(ok, msg)

        res_ucs = ucs.solve(board, s0, cost_mode="uniform")
        res_astar = astar.solve(board, s0, cost_mode="uniform", use_heuristic=True)
        res_astar_zero = astar.solve(board, s0, cost_mode="uniform", use_heuristic=False)
        self.assertEqual(res_ucs.total_cost, 3)
        self.assertEqual(res_astar.total_cost, 3)
        self.assertEqual(res_astar_zero.total_cost, 3)

    def test_medium_puzzle_optimality_and_expansion(self) -> None:
        board, s0 = parse_puzzle(MEDIUM_PUZZLE)

        res_dfs = dfs.solve(board, s0)
        res_ucs = ucs.solve(board, s0, cost_mode="uniform")
        res_astar = astar.solve(board, s0, cost_mode="uniform", use_heuristic=True)
        res_astar_zero = astar.solve(board, s0, cost_mode="uniform", use_heuristic=False)

        for res in (res_dfs, res_ucs, res_astar, res_astar_zero):
            self.assertEqual(res.status, "SOLVED")
            ok, msg = verify_solution(board, s0, res.actions)
            self.assertTrue(ok, msg)

        self.assertEqual(res_ucs.total_cost, res_astar.total_cost)
        self.assertEqual(res_ucs.total_cost, res_astar_zero.total_cost)
        self.assertLessEqual(res_ucs.total_cost, res_dfs.total_cost)
        self.assertLessEqual(res_astar.expanded, res_astar_zero.expanded)
        self.assertLessEqual(res_astar.expanded, res_ucs.expanded)

    def test_cost_modes_in_ucs_and_astar(self) -> None:
        board, s0 = parse_puzzle(COST_DIFF_PUZZLE)
        for mode in ("uniform", "distance", "vehicle_length"):
            res_ucs = ucs.solve(board, s0, cost_mode=mode)
            res_astar = astar.solve(board, s0, cost_mode=mode)
            self.assertEqual(res_ucs.status, "SOLVED")
            self.assertEqual(res_astar.status, "SOLVED")
            self.assertEqual(res_ucs.total_cost, res_astar.total_cost)
            ok_u, msg_u = verify_solution(board, s0, res_ucs.actions)
            ok_a, msg_a = verify_solution(board, s0, res_astar.actions)
            self.assertTrue(ok_u, msg_u)
            self.assertTrue(ok_a, msg_a)

    def test_unsolvable_puzzle(self) -> None:
        board, s0 = parse_puzzle(UNSOLVABLE_PUZZLE)
        for solver in (dfs.solve, ucs.solve, astar.solve):
            res = solver(board, s0)
            self.assertEqual(res.status, "UNSOLVABLE")
            self.assertEqual(res.actions, [])

    def test_limits_timeout_and_dfs_max_depth(self) -> None:
        sample_path = Path(__file__).parent / "sample_spec.json"
        board, s0 = load_puzzle(sample_path)

        timeout_limits = SearchLimits(timeout_sec=-1.0)
        for solver in (dfs.solve, ucs.solve, astar.solve):
            res = solver(board, s0, limits=timeout_limits)
            self.assertEqual(res.status, "TIMEOUT")

        res_depth = dfs.solve(board, s0, limits=SearchLimits(max_depth=1))
        self.assertEqual(res_depth.status, "UNSOLVABLE")

    def test_initial_goal_state(self) -> None:
        sample_path = Path(__file__).parent / "sample_spec.json"
        board, s0 = load_puzzle(sample_path)
        goal = State(positions=s0.positions, exited=True)
        for solver in (dfs.solve, ucs.solve, astar.solve):
            res = solver(board, goal)
            self.assertEqual(res.status, "SOLVED")
            self.assertEqual(res.actions, [])
            self.assertEqual(res.total_cost, 0)
            self.assertEqual(res.path_length, 0)


if __name__ == "__main__":
    unittest.main()
