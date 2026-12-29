"""State-space search for Towers of Hanoi: BFS and A* with two heuristics.

A state is a tuple of pegs, one per disk, smallest disk first. With 3 disks,
(0, 0, 2) means disks 1 and 2 are on peg A and disk 3 is on peg C.
Every move costs 1, and n disks give 3^n reachable states.
"""

from collections import deque
from functools import lru_cache
from heapq import heappop, heappush
from itertools import count
from typing import NamedTuple

PEGS = "ABC"
GOAL_PEG = 2


class Result(NamedTuple):
    moves: list    # [("A", "C"), ...]
    expanded: int  # states whose neighbours were generated


def to_state(pegs):
    """Convert {"A": [3, 1], "B": [2], "C": []} to (0, 1, 0)."""
    where = {disk: PEGS.index(peg) for peg, disks in pegs.items() for disk in disks}
    return tuple(where[disk] for disk in sorted(where))


def neighbours(state):
    """Yield ((source, destination), next_state) for every legal move."""
    tops = {}
    for disk, peg in enumerate(state):
        tops.setdefault(peg, disk)  # smallest disk on each peg is its top
    for src, disk in tops.items():
        for dest in range(3):
            if dest != src and disk < tops.get(dest, len(state)):
                yield (PEGS[src], PEGS[dest]), state[:disk] + (dest,) + state[disk + 1:]


def _path(parents, state):
    moves = []
    while parents[state] is not None:
        state, move = parents[state]
        moves.append(move)
    return moves[::-1]


def bfs(start):
    """Breadth-first search: optimal because every move costs the same."""
    goal = (GOAL_PEG,) * len(start)
    parents = {start: None}
    frontier = deque([start])
    expanded = 0
    while frontier:
        state = frontier.popleft()
        if state == goal:
            return Result(_path(parents, state), expanded)
        expanded += 1
        for move, following in neighbours(state):
            if following not in parents:
                parents[following] = (state, move)
                frontier.append(following)
    raise ValueError("goal is unreachable")


def misplaced(state):
    """Heuristic: every disk that is not on the goal peg must move at least once."""
    return sum(peg != GOAL_PEG for peg in state)


@lru_cache(maxsize=None)
def _pattern_database(n):
    """Exact distance to the goal for every state of an n-disk puzzle."""
    goal = (GOAL_PEG,) * n
    distance = {goal: 0}
    frontier = deque([goal])
    while frontier:
        state = frontier.popleft()
        for _, following in neighbours(state):
            if following not in distance:
                distance[following] = distance[state] + 1
                frontier.append(following)
    return distance


def pattern(state):
    """Heuristic: additive pattern database.

    Solve the smaller half and the larger half of the disks as two separate
    puzzles and add the costs. Each part ignores the other's disks, so it never
    overestimates, and no move is counted twice, so the sum is still admissible.
    """
    half = len(state) // 2
    return _pattern_database(half)[state[:half]] + _pattern_database(len(state) - half)[state[half:]]


def astar(start, heuristic=pattern):
    """A* search: optimal because both heuristics are admissible and consistent."""
    goal = (GOAL_PEG,) * len(start)
    parents = {start: None}
    cost = {start: 0}
    order = count()  # tie-breaker: newest state first
    frontier = [(heuristic(start), 0, start)]
    closed = set()
    while frontier:
        _, _, state = heappop(frontier)
        if state in closed:
            continue
        if state == goal:
            return Result(_path(parents, state), len(closed))
        closed.add(state)
        for move, following in neighbours(state):
            new_cost = cost[state] + 1
            if new_cost < cost.get(following, float("inf")):
                cost[following] = new_cost
                parents[following] = (state, move)
                heappush(frontier, (new_cost + heuristic(following), -next(order), following))
    raise ValueError("goal is unreachable")
