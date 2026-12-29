import unittest

from solver import hanoi, is_legal, optimal_moves


class SolverTests(unittest.TestCase):
    def test_solves_legally_in_optimal_moves(self):
        for n in range(1, 11):
            with self.subTest(disks=n):
                pegs = {"A": list(range(n, 0, -1)), "B": [], "C": []}
                count = 0
                for src, dest in hanoi(n):
                    self.assertTrue(is_legal(pegs, src, dest))
                    pegs[dest].append(pegs[src].pop())
                    count += 1
                self.assertEqual(pegs["C"], list(range(n, 0, -1)))
                self.assertEqual(count, optimal_moves(n))

    def test_zero_disks_needs_no_moves(self):
        self.assertEqual(list(hanoi(0)), [])

    def test_illegal_moves_are_rejected(self):
        pegs = {"A": [3, 2], "B": [1], "C": []}
        self.assertFalse(is_legal(pegs, "A", "B"))  # larger onto smaller
        self.assertFalse(is_legal(pegs, "C", "A"))  # empty source
        self.assertTrue(is_legal(pegs, "B", "A"))


if __name__ == "__main__":
    unittest.main()
