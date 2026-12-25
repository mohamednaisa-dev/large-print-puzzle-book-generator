"""Word-search grids that keep every listed word findable."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from .languages import Language, normalize_word

# (row delta, column delta). Horizontal "forward" depends on the script.
_ALL_DIRS = (
    (0, 1),
    (0, -1),
    (1, 0),
    (-1, 0),
    (1, 1),
    (1, -1),
    (-1, 1),
    (-1, -1),
)


@dataclass
class Placement:
    word: str
    display: str
    row: int
    col: int
    d_row: int
    d_col: int

    def cells(self) -> list[tuple[int, int]]:
        return [
            (self.row + i * self.d_row, self.col + i * self.d_col)
            for i in range(len(self.word))
        ]


@dataclass
class WordSearch:
    grid: list[list[str]]
    placements: list[Placement]
    language: Language
    skipped: list[str] = field(default_factory=list)

    @property
    def size(self) -> int:
        return len(self.grid)

    def word_at(self, placement: Placement) -> str:
        return "".join(self.grid[r][c] for r, c in placement.cells())


def _directions(language: Language, difficulty: str) -> list[tuple[int, int]]:
    forward = (0, -1) if language.rtl else (0, 1)
    down = (1, 0)
    if difficulty == "easy":
        return [forward, down]
    if difficulty == "medium":
        diag = (1, -1) if language.rtl else (1, 1)
        return [forward, down, diag]
    return list(_ALL_DIRS)


def _fits(grid: list[list[str]], word: str, row: int, col: int, d_row: int, d_col: int) -> bool:
    size = len(grid)
    for i, ch in enumerate(word):
        r = row + i * d_row
        c = col + i * d_col
        if not (0 <= r < size and 0 <= c < size):
            return False
        existing = grid[r][c]
        if existing not in ("", ch):
            return False
    return True


def _place(grid: list[list[str]], word: str, row: int, col: int, d_row: int, d_col: int) -> None:
    for i, ch in enumerate(word):
        grid[row + i * d_row][col + i * d_col] = ch


def generate_wordsearch(
    words: list[str],
    language: Language,
    *,
    difficulty: str = "medium",
    seed: int = 1,
    size: int | None = None,
) -> WordSearch:
    if difficulty not in {"easy", "medium", "hard"}:
        raise ValueError("difficulty must be easy, medium, or hard")
    rng = random.Random(seed)
    prepared: list[tuple[str, str]] = []
    seen: set[str] = set()
    skipped: list[str] = []
    for raw in words:
        try:
            grid_word = normalize_word(raw, language)
        except ValueError:
            skipped.append(raw)
            continue
        if grid_word in seen:
            continue
        seen.add(grid_word)
        prepared.append((grid_word, raw.strip()))
    if not prepared:
        raise ValueError("No usable words for this word search.")
    prepared.sort(key=lambda item: len(item[0]), reverse=True)
    longest = len(prepared[0][0])
    grid_size = size or max(12, longest + 1, min(16, 8 + len(prepared) // 2))
    if grid_size < longest:
        raise ValueError(f"Grid size {grid_size} is smaller than the longest word ({longest}).")
    if grid_size > 18:
        raise ValueError("Large-print grids stay at 18 letters or fewer on a side.")

    directions = _directions(language, difficulty)
    grid = [["" for _ in range(grid_size)] for _ in range(grid_size)]
    placements: list[Placement] = []

    for grid_word, display in prepared:
        spots: list[tuple[int, int, int, int]] = []
        for d_row, d_col in directions:
            for row in range(grid_size):
                for col in range(grid_size):
                    if _fits(grid, grid_word, row, col, d_row, d_col):
                        spots.append((row, col, d_row, d_col))
        if not spots:
            skipped.append(display)
            continue
        row, col, d_row, d_col = rng.choice(spots)
        _place(grid, grid_word, row, col, d_row, d_col)
        placements.append(Placement(grid_word, display, row, col, d_row, d_col))

    alphabet = list(language.alphabet)
    for row in range(grid_size):
        for col in range(grid_size):
            if grid[row][col] == "":
                grid[row][col] = rng.choice(alphabet)

    puzzle = WordSearch(grid=grid, placements=placements, language=language, skipped=skipped)
    for placement in placements:
        if puzzle.word_at(placement) != placement.word:
            raise RuntimeError(f"Placement check failed for {placement.word}")
    # Large-print books should keep the words. If some did not fit, try a slightly larger grid once.
    if skipped and size is None and grid_size < 16:
        return generate_wordsearch(
            words,
            language,
            difficulty=difficulty,
            seed=seed + 1,
            size=min(16, grid_size + 2),
        )
    return puzzle
