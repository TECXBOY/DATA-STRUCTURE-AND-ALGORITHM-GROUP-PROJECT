"""
Problem 1 - Tower of Hanoi (recursion + stacks)

Each peg is a real stack, so a move is a pop from one peg and a push onto
another. The recursion decides WHICH move comes next; the stacks hold the
actual state of the puzzle and let us refuse any illegal move.

Usage:  python problem1_hanoi.py        (asks for n)
        python problem1_hanoi.py 3      (n given on the command line)
"""
import sys


class Stack:
    """Minimal LIFO stack built on a Python list."""

    def __init__(self):
        self._items = []

    def push(self, item):
        self._items.append(item)

    def pop(self):
        if self.is_empty():
            raise IndexError("pop from empty stack")
        return self._items.pop()

    def peek(self):
        return self._items[-1] if self._items else None

    def is_empty(self):
        return len(self._items) == 0

    def as_list(self):
        return list(self._items)          # bottom -> top


def show_state(pegs):
    """One-line picture of the three pegs, bottom disk first."""
    return "   ".join(f"{name}:{pegs[name].as_list()}" for name in "ABC")


def move_disk(pegs, src, dst):
    disk = pegs[src].pop()
    top = pegs[dst].peek()
    if top is not None and top < disk:    # never put a big disk on a small one
        raise ValueError(f"illegal move: disk {disk} onto disk {top}")
    pegs[dst].push(disk)
    return disk


def hanoi(n, src, dst, spare, pegs, moves):
    """Move n disks from src to dst using spare as the helper peg."""
    if n == 0:                             # base case: nothing to move
        return
    hanoi(n - 1, src, spare, dst, pegs, moves)      # clear the way
    disk = move_disk(pegs, src, dst)                # move the biggest one
    moves.append((len(moves) + 1, disk, src, dst))
    print(f"Move {len(moves):>3}: disk {disk} from {src} to {dst}"
          f"      [{show_state(pegs)}]")
    hanoi(n - 1, spare, dst, src, pegs, moves)      # rebuild on top of it


def main():
    if len(sys.argv) > 1:
        n = int(sys.argv[1])
    else:
        n = int(input("Number of disks (n): "))
    if n < 1:
        print("n must be at least 1")
        return

    pegs = {"A": Stack(), "B": Stack(), "C": Stack()}
    for disk in range(n, 0, -1):           # biggest disk goes in first
        pegs["A"].push(disk)

    print(f"Tower of Hanoi with {n} disk(s): A (source) -> C (target), B is the spare\n")
    print(f"Start{' ' * 29}[{show_state(pegs)}]")
    moves = []
    hanoi(n, "A", "C", "B", pegs, moves)

    print(f"\nTotal moves  : {len(moves)}")
    print(f"Minimum 2^n-1: {2 ** n - 1}")
    ok = pegs["C"].as_list() == list(range(n, 0, -1)) and len(moves) == 2 ** n - 1
    print("Solved correctly:", ok)


if __name__ == "__main__":
    main()
