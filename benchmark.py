"""Compare the solvers. Run: python benchmark.py"""

import random
from statistics import mean
from time import perf_counter

from search import astar, bfs, misplaced, pattern
from solver import hanoi

SEARCHES = {
    "BFS": bfs,
    "A* misplaced": lambda s: astar(s, misplaced),
    "A* pattern DB": lambda s: astar(s, pattern),
}


def measure(solve, starts):
    """Average moves, states expanded and milliseconds over the start states."""
    results, times = [], []
    for start in starts:
        began = perf_counter()
        results.append(solve(start))
        times.append((perf_counter() - began) * 1000)
    return (mean(len(r.moves) for r in results), mean(r.expanded for r in results), mean(times))


def main(sizes=range(3, 11), samples=30):
    rng = random.Random(0)
    for title, make in (
        ("Standard start (all disks on A)", lambda n: [(0,) * n]),
        (f"Random positions (mean of {samples})",
         lambda n: [tuple(rng.choices(range(3), k=n)) for _ in range(samples)]),
    ):
        print(f"\n{title}\n{'disks':>5}  {'method':<14}{'moves':>8}{'expanded':>10}{'ms':>9}")
        for n in sizes:
            starts = make(n)
            for name, solve in SEARCHES.items():
                moves, expanded, ms = measure(solve, starts)
                print(f"{n:>5}  {name:<14}{moves:>8.0f}{expanded:>10.0f}{ms:>9.2f}")
            if len(starts) == 1:
                began = perf_counter()
                moves = len(list(hanoi(n)))
                print(f"{n:>5}  {'Recursion':<14}{moves:>8}{'-':>10}{(perf_counter() - began) * 1000:>9.2f}")


if __name__ == "__main__":
    main()
