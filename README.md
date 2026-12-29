# Towers of Hanoi: AI Search Solver and Game

A desktop app in Python and Tkinter that solves the Towers of Hanoi with recursion, breadth-first search (BFS) and A*. Watch each algorithm work, or play it yourself and ask A* for the best next move.

![A* solving 5 disks](docs/demo.gif)

## Features

- **Four solvers:** recursion, BFS, and A* with two heuristics, animated at adjustable speed
- **Human mode:** click to move disks, with illegal moves rejected
- **Hint:** A* finds the best next move from any position
- **Finish for me:** A* completes the puzzle from wherever you are
- **Live counter:** your moves against the optimal number
- 1 to 10 disks

![A hint in human mode](docs/human-mode.png)

## Run it

Needs Python 3 and nothing else. On Linux, you may need to install Tkinter first (`sudo apt install python3-tk`).

```bash
git clone https://github.com/Omaryasser14/towers-of-hanoi.git
cd towers-of-hanoi
python main.py
```

Run the tests and the benchmark:

```bash
python -m unittest
python benchmark.py
```

## How it works

**Recursion** uses the known structure of the puzzle: move *n − 1* disks out of the way, move the largest, then move the *n − 1* disks back on top. It is optimal, but this version only works when all disks start on A.

**Search** knows only the rules. A state records which peg each disk is on, which gives 3ⁿ states, and every move costs 1. Search works from any position, so it powers the hints.

- **BFS** explores states in order of distance, so its first solution is the shortest.
- **A\* (misplaced disks)** estimates the remaining moves as the number of disks not on C.
- **A\* (pattern database)** splits the disks into a smaller and a larger half, looks up the exact cost of each half as its own puzzle, and adds the two. Neither half counts the other's moves, so the estimate never exceeds the true cost.

## Results

Standard start, all disks on A. All methods found the optimal number of moves.

| Disks | Moves | BFS states | A\* misplaced | A\* pattern DB | Saved by pattern DB |
|---:|---:|---:|---:|---:|---:|
| 5 | 31 | 232 | 171 | 143 | 38% |
| 6 | 63 | 686 | 567 | 486 | 29% |
| 8 | 255 | 6,390 | 5,783 | 5,095 | 20% |
| 10 | 1,023 | 58,366 | 55,575 | 50,128 | 14% |

What this shows:

- A better heuristic explores fewer states, but the benefit shrinks as the puzzle grows. Splitting the disks ignores how the halves block each other, and that is where most of the moves come from.
- **BFS was still faster in time at 10 disks** (about 150 ms against 225 ms for A\* with the pattern database), because A\* pays for a priority queue and heuristic lookups. Times vary by machine.
- Recursion beats both (under 1 ms), because it already knows the answer's structure. Search is worth its cost when the position is arbitrary.

## Design

The solver runs on a background thread so the window stays responsive. Tkinter is not thread-safe, so the thread only puts messages on a queue, and the main thread applies and draws them.

| File | Purpose |
|---|---|
| `solver.py` | Recursive solver and move rules |
| `search.py` | BFS, A\* and the heuristics |
| `benchmark.py` | Compares the solvers |
| `main.py` | Tkinter interface |
| `test_solver.py` | Checks recursion on 1 to 10 disks |
| `test_search.py` | Checks A\* against BFS from every position up to 5 disks, and that both heuristics are admissible and consistent |
| `docs/report.pdf` | Original course report |

## Changes since the course submission

The report describes the submitted version. The code here was extended and cleaned up afterwards:

- Added BFS, A\*, hints, "Finish for me" and the benchmark. The submission had recursion only
- Stopping a run or starting a second one no longer shows a false "Solved!"
- All interface updates now happen on the main thread
- The disk count is limited to 1 to 10 (0 used to crash the solver)
- The solvers are separate from the interface, and have tests

## Team

Built by Amr Yehya, Ziad Ashraf and Omar Yasser for the Artificial Intelligence course (CSE464A), MSA University, Spring 2026.
