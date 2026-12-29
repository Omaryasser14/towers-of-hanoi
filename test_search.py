import unittest
from itertools import product

from search import astar, bfs, misplaced, neighbours, pattern, to_state
from solver import is_legal, optimal_moves


class SearchTests(unittest.TestCase):
    def test_every_position_is_solved_optimally(self):
        for n in range(1, 6):
            for start in product(range(3), repeat=n):
                best = len(bfs(start).moves)
                self.assertEqual(len(astar(start, misplaced).moves), best)
                self.assertEqual(len(astar(start, pattern).moves), best)

    def test_standard_start_matches_the_formula(self):
        for n in range(1, 9):
            self.assertEqual(len(bfs((0,) * n).moves), optimal_moves(n))
            self.assertEqual(len(astar((0,) * n).moves), optimal_moves(n))

    def test_heuristics_are_admissible_and_consistent(self):
        for state in product(range(3), repeat=5):
            distance = len(bfs(state).moves)
            for heuristic in (misplaced, pattern):
                self.assertLessEqual(heuristic(state), distance)
                for _, following in neighbours(state):
                    self.assertLessEqual(heuristic(state), 1 + heuristic(following))

    def test_solution_is_legal_from_a_scattered_position(self):
        pegs = {"A": [5, 2], "B": [4, 1], "C": [3]}
        for src, dest in astar(to_state(pegs)).moves:
            self.assertTrue(is_legal(pegs, src, dest))
            pegs[dest].append(pegs[src].pop())
        self.assertEqual(pegs["C"], [5, 4, 3, 2, 1])


if __name__ == "__main__":
    unittest.main()
