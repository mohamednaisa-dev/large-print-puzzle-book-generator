"""Perfect mazes: exactly one path between any two cells."""

from __future__ import annotations

import random
from dataclasses import dataclass


# Walls stored as sets of blocked moves. A cell is (row, col).
# Neighbour order: north, east, south, west.
_DELTA = ((-1, 0), (0, 1), (1, 0), (0, -1))


@dataclass
class Maze:
    rows: int
    cols: int
        # walls[r][c] is a 4-tuple: True means a closed wall to the N, E, S, W.
    walls: list[list[tuple[bool, bool, bool, bool]]]
    solution: list[tuple[int, int]]
    difficulty: str

    @property
    def start(self) -> tuple[int, int]:
        return (0, 0)

    @property
    def finish(self) -> tuple[int, int]:
        return (self.rows - 1, self.cols - 1)


_SIZES = {"easy": 8, "medium": 11, "hard": 14}


def generate_maze(*, difficulty: str = "medium", seed: int = 1) -> Maze:
    if difficulty not in _SIZES:
        raise ValueError("difficulty must be easy, medium, or hard")
    size = _SIZES[difficulty]
    rng = random.Random(seed)
    # Start with every wall closed.
    walls = [[[True, True, True, True] for _ in range(size)] for _ in range(size)]
    visited = [[False] * size for _ in range(size)]

    def carve(row: int, col: int) -> None:
        visited[row][col] = True
        order = [0, 1, 2, 3]
        rng.shuffle(order)
        for direction in order:
            d_row, d_col = _DELTA[direction]
            nr, nc = row + d_row, col + d_col
            if 0 <= nr < size and 0 <= nc < size and not visited[nr][nc]:
                walls[row][col][direction] = False
                walls[nr][nc][(direction + 2) % 4] = False
                carve(nr, nc)

    carve(0, 0)
    # Open a visible entrance at the start and an exit at the finish.
    walls[0][0][0] = False
    walls[size - 1][size - 1][2] = False
    closed = [
        [tuple(walls[r][c]) for c in range(size)]
        for r in range(size)
    ]
    solution = _shortest_path(closed, (0, 0), (size - 1, size - 1))
    if not solution:
        raise RuntimeError("Maze has no path from start to finish.")
    return Maze(
        rows=size,
        cols=size,
        walls=closed,  # type: ignore[arg-type]
        solution=solution,
        difficulty=difficulty,
    )


def _shortest_path(
    walls: list[list[tuple[bool, bool, bool, bool]]],
    start: tuple[int, int],
    finish: tuple[int, int],
) -> list[tuple[int, int]]:
    rows, cols = len(walls), len(walls[0])
    prev: dict[tuple[int, int], tuple[int, int] | None] = {start: None}
    queue = [start]
    while queue:
        row, col = queue.pop(0)
        if (row, col) == finish:
            break
        for direction, (d_row, d_col) in enumerate(_DELTA):
            if walls[row][col][direction]:
                continue
            nr, nc = row + d_row, col + d_col
            if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in prev:
                # passages True means the wall is closed in generate(); see note below.
                prev[(nr, nc)] = (row, col)
                queue.append((nr, nc))
    if finish not in prev:
        return []
    path = []
    cursor: tuple[int, int] | None = finish
    while cursor is not None:
        path.append(cursor)
        cursor = prev[cursor]
    path.reverse()
    return path
