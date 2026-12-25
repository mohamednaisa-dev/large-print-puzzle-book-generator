"""Sudoku puzzles with exactly one solution."""

from __future__ import annotations

import random
from dataclasses import dataclass


Grid = list[list[int]]


@dataclass
class Sudoku:
    puzzle: Grid
    solution: Grid
    difficulty: str


def _box_ok(grid: Grid, row: int, col: int, value: int) -> bool:
    if any(grid[row][c] == value for c in range(9)):
        return False
    if any(grid[r][col] == value for r in range(9)):
        return False
    br, bc = 3 * (row // 3), 3 * (col // 3)
    for r in range(br, br + 3):
        for c in range(bc, bc + 3):
            if grid[r][c] == value:
                return False
    return True


def _find_empty(grid: Grid) -> tuple[int, int] | None:
    for r in range(9):
        for c in range(9):
            if grid[r][c] == 0:
                return r, c
    return None


def _solve(grid: Grid, limit: int = 2) -> int:
    """Count solutions, stopping once `limit` is reached."""
    empty = _find_empty(grid)
    if empty is None:
        return 1
    row, col = empty
    count = 0
    for value in range(1, 10):
        if _box_ok(grid, row, col, value):
            grid[row][col] = value
            count += _solve(grid, limit - count)
            grid[row][col] = 0
            if count >= limit:
                return count
    return count


def _fill(grid: Grid, rng: random.Random) -> bool:
    empty = _find_empty(grid)
    if empty is None:
        return True
    row, col = empty
    values = list(range(1, 10))
    rng.shuffle(values)
    for value in values:
        if _box_ok(grid, row, col, value):
            grid[row][col] = value
            if _fill(grid, rng):
                return True
            grid[row][col] = 0
    return False


_CLUES = {"easy": 40, "medium": 32, "hard": 26}


def generate_sudoku(*, difficulty: str = "medium", seed: int = 1) -> Sudoku:
    if difficulty not in _CLUES:
        raise ValueError("difficulty must be easy, medium, or hard")
    rng = random.Random(seed)
    solution = [[0] * 9 for _ in range(9)]
    if not _fill(solution, rng):
        raise RuntimeError("Could not build a solved sudoku grid.")
    puzzle = [row[:] for row in solution]
    cells = [(r, c) for r in range(9) for c in range(9)]
    rng.shuffle(cells)
    target = _CLUES[difficulty]
    remaining = 81
    for row, col in cells:
        if remaining <= target:
            break
        saved = puzzle[row][col]
        puzzle[row][col] = 0
        trial = [r[:] for r in puzzle]
        if _solve(trial, limit=2) != 1:
            puzzle[row][col] = saved
        else:
            remaining -= 1
    check = [r[:] for r in puzzle]
    if _solve(check, limit=2) != 1:
        raise RuntimeError("Generated sudoku does not have a unique solution.")
    return Sudoku(puzzle=puzzle, solution=solution, difficulty=difficulty)


def count_solutions(puzzle: Grid) -> int:
    return _solve([row[:] for row in puzzle], limit=2)
