"""Recursive Towers of Hanoi solver (no GUI code, so it can be tested alone)."""


def hanoi(n, src="A", dest="C", aux="B"):
    """Yield the optimal sequence of (source, destination) moves for n disks."""
    if n <= 0:
        return
    yield from hanoi(n - 1, src, aux, dest)
    yield src, dest
    yield from hanoi(n - 1, aux, dest, src)


def optimal_moves(n):
    """Minimum number of moves needed for n disks: 2^n - 1."""
    return 2 ** n - 1


def is_legal(pegs, src, dest):
    """A move is legal if src has a disk and dest's top disk is not smaller."""
    return bool(pegs[src]) and (not pegs[dest] or pegs[dest][-1] > pegs[src][-1])
