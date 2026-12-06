import unittest
from pathlib import Path

from Source.algorithms import astar, bfs, dfs, ucs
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

BOARD_7X7_PUZZLE = {
    "size": 7,
    "target": "X",
    "exit": {"edge": "right", "row": 3},
    "vehicles": [
        {"id": "X", "orientation": "H", "row": 3, "col": 0, "length": 2},
        {"id": "A", "orientation": "V", "row": 2, "col": 3, "length": 3},
        {"id": "B", "orientation": "H", "row": 5, "col": 2, "length": 2},
    ],
}


class TestBFSAndFourSolvers(unittest.TestCase):
    def test_bfs_on_sample_spec(self) -> None:
        board, s0 = load_puzzle(Path(__file__).parent / "sample_spec.json")
        res = bfs.solve(board, s0)
        self.assertEqual(res.status, "SOLVED")
        self.assertEqual(res.path_length, 3)
        self.assertEqual(res.total_cost, 3)
        self.assertGreater(res.expanded, 0)
        self.assertGreaterEqual(res.generated, res.expanded)
        ok, msg = verify_solution(board, s0, res.actions)
        self.assertTrue(ok, msg)

    def test_bfs_matches_ucs_and_astar_on_uniform_cost(self) -> None:
        for puzzle in (MEDIUM_PUZZLE, BOARD_7X7_PUZZLE):
            board, s0 = parse_puzzle(puzzle)
            res_bfs = bfs.solve(board, s0, cost_mode="uniform")
            res_ucs = ucs.solve(board, s0, cost_mode="uniform")
            res_astar = astar.solve(board, s0, cost_mode="uniform")
            res_dfs = dfs.solve(board, s0, cost_mode="uniform")

            for res in (res_bfs, res_ucs, res_astar, res_dfs):
                self.assertEqual(res.status, "SOLVED")
                ok, msg = verify_solution(board, s0, res.actions)
                self.assertTrue(ok, msg)

            self.assertEqual(res_bfs.total_cost, res_ucs.total_cost)
            self.assertEqual(res_bfs.path_length, res_ucs.path_length)
            self.assertEqual(res_bfs.total_cost, res_astar.total_cost)
            self.assertLessEqual(res_bfs.path_length, res_dfs.path_length)

    def test_direct_exit_edge_case(self) -> None:
        board, s0 = parse_puzzle(
            {
                "size": 6,
                "target": "X",
                "exit": {"edge": "right", "row": 2},
                "vehicles": [
                    {"id": "X", "orientation": "H", "row": 2, "col": 4, "length": 2},
                ],
            }
        )
        for solver in (bfs.solve, dfs.solve, ucs.solve, astar.solve):
            res = solver(board, s0)
            self.assertEqual(res.status, "SOLVED")
            self.assertEqual(res.path_length, 1)
            self.assertEqual(res.actions[0].kind, "EXIT")
            ok, msg = verify_solution(board, s0, res.actions)
            self.assertTrue(ok, msg)

    def test_unsolvable_all_four_solvers(self) -> None:
        board, s0 = parse_puzzle(UNSOLVABLE_PUZZLE)
        for solver in (bfs.solve, dfs.solve, ucs.solve, astar.solve):
            res = solver(board, s0)
            self.assertEqual(res.status, "UNSOLVABLE")
            self.assertEqual(res.actions, [])

    def test_initial_goal_state(self) -> None:
        board, s0 = load_puzzle(Path(__file__).parent / "sample_spec.json")
        goal = State(positions=s0.positions, exited=True)
        res = bfs.solve(board, goal)
        self.assertEqual(res.status, "SOLVED")
        self.assertEqual(res.actions, [])
        self.assertEqual(res.total_cost, 0)
        self.assertEqual(res.path_length, 0)
        self.assertEqual(res.expanded, 0)

    def test_timeout_and_oom_limits(self) -> None:
        board, s0 = load_puzzle(Path(__file__).parent / "sample_spec.json")
        res_timeout = bfs.solve(board, s0, limits=SearchLimits(timeout_sec=-1.0))
        self.assertEqual(res_timeout.status, "TIMEOUT")

        res_oom = bfs.solve(board, s0, limits=SearchLimits(max_memory_mb=-1.0))
        self.assertEqual(res_oom.status, "OUT_OF_MEMORY")


if __name__ == "__main__":
    unittest.main()
