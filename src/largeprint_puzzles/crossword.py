"""A compact interlocking crossword from words and clues."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from .languages import Language, normalize_word


@dataclass
class Entry:
    number: int
    answer: str
    clue: str
    row: int
    col: int
    direction: str  # "across" or "down"
    display: str


@dataclass
class Crossword:
    grid: list[list[str | None]]  # None means a block
    entries: list[Entry]
    language: Language
    skipped: list[str] = field(default_factory=list)

    @property
    def rows(self) -> int:
        return len(self.grid)

    @property
    def cols(self) -> int:
        return len(self.grid[0]) if self.grid else 0


def _delta(direction: str, rtl: bool) -> tuple[int, int]:
    if direction == "down":
        return (1, 0)
    # Arabic across words start on the right and run left.
    return (0, -1) if rtl else (0, 1)


def _can_place(
    grid: list[list[str | None]],
    answer: str,
    row: int,
    col: int,
    direction: str,
    rtl: bool,
) -> bool:
    rows, cols = len(grid), len(grid[0])
    d_row, d_col = _delta(direction, rtl)
    end_r = row + d_row * (len(answer) - 1)
    end_c = col + d_col * (len(answer) - 1)
    if not (0 <= row < rows and 0 <= col < cols and 0 <= end_r < rows and 0 <= end_c < cols):
        return False
    before = (row - d_row, col - d_col)
    after = (end_r + d_row, end_c + d_col)
    for br, bc in (before, after):
        if 0 <= br < rows and 0 <= bc < cols and grid[br][bc] not in (None, ""):
            return False
    crossed = 0
    for i, ch in enumerate(answer):
        r = row + i * d_row
        c = col + i * d_col
        current = grid[r][c]
        if current not in (None, "", ch):
            return False
        if current == ch:
            crossed += 1
        if current in (None, ""):
            side = ((1, 0), (-1, 0)) if direction == "across" else ((0, 1), (0, -1))
            for s_row, s_col in side:
                sr, sc = r + s_row, c + s_col
                if 0 <= sr < rows and 0 <= sc < cols and grid[sr][sc] not in (None, ""):
                    return False
    empty = all(cell in (None, "") for line in grid for cell in line)
    return crossed > 0 or empty


def _write(
    grid: list[list[str | None]],
    answer: str,
    row: int,
    col: int,
    direction: str,
    rtl: bool,
) -> None:
    d_row, d_col = _delta(direction, rtl)
    for i, ch in enumerate(answer):
        grid[row + i * d_row][col + i * d_col] = ch


def generate_crossword(
    items: list[tuple[str, str]],
    language: Language,
    *,
    seed: int = 1,
    size: int = 13,
) -> Crossword:
    best: Crossword | None = None
    for offset in range(12):
        candidate = _generate_once(items, language, seed=seed + offset, size=size)
        if best is None or len(candidate.entries) > len(best.entries):
            best = candidate
        if best is not None and len(best.entries) >= 8:
            break
    assert best is not None
    return best


def _generate_once(
    items: list[tuple[str, str]],
    language: Language,
    *,
    seed: int,
    size: int,
) -> Crossword:
    rng = random.Random(seed)
    rtl = language.rtl
    prepared: list[tuple[str, str, str]] = []
    seen: set[str] = set()
    skipped: list[str] = []
    for word, clue in items:
        try:
            answer = normalize_word(word, language)
        except ValueError:
            skipped.append(word)
            continue
        if answer in seen or len(answer) > size:
            skipped.append(word)
            continue
        seen.add(answer)
        prepared.append((answer, clue, word.strip()))
    if len(prepared) < 3:
        raise ValueError("A crossword needs at least three usable words.")
    prepared.sort(key=lambda item: len(item[0]), reverse=True)

    grid: list[list[str | None]] = [[None for _ in range(size)] for _ in range(size)]
    placed: list[tuple[str, str, str, int, int, str]] = []

    first, first_clue, first_display = prepared[0]
    start_row = size // 2
    if rtl:
        start_col = min(size - 1, (size + len(first)) // 2)
    else:
        start_col = max(0, (size - len(first)) // 2)
    if not _can_place(grid, first, start_row, start_col, "across", rtl):
        raise ValueError("The longest word does not fit the crossword grid.")
    _write(grid, first, start_row, start_col, "across", rtl)
    placed.append((first, first_clue, first_display, start_row, start_col, "across"))

    pending = prepared[1:]
    # Place the words that cross the current grid first, and prefer the
    # placement with the most shared letters. A single left-to-right pass
    # leaves short Japanese and Arabic lists looking like a tiny crossword.
    progress = True
    while pending and progress:
        progress = False
        pending.sort(
            key=lambda item: sum(ch in {cell for line in grid for cell in line if cell} for ch in item[0]),
            reverse=True,
        )
        still: list[tuple[str, str, str]] = []
        for answer, clue, display in pending:
            options: list[tuple[int, int, int, str]] = []
            for r in range(size):
                for c in range(size):
                    for direction in ("across", "down"):
                        if not _can_place(grid, answer, r, c, direction, rtl):
                            continue
                        d_row, d_col = _delta(direction, rtl)
                        crossings = sum(
                            grid[r + i * d_row][c + i * d_col] == answer[i]
                            for i in range(len(answer))
                        )
                        if crossings == 0:
                            continue
                        options.append((crossings, r, c, direction))
            if not options:
                still.append((answer, clue, display))
                continue
            top = max(item[0] for item in options)
            _crossings, row, col, direction = rng.choice([item for item in options if item[0] == top])
            _write(grid, answer, row, col, direction, rtl)
            placed.append((answer, clue, display, row, col, direction))
            progress = True
        pending = still
    skipped.extend(display for _answer, _clue, display in pending)

    starts: dict[tuple[int, int], int] = {}
    number = 1
    reading = [
        (row, col, direction, answer, clue, display)
        for answer, clue, display, row, col, direction in placed
    ]
    # Number from the top. For Arabic, number from the right.
    reading.sort(
        key=lambda item: (
            item[0],
            -item[1] if rtl else item[1],
            0 if item[2] == "across" else 1,
        )
    )
    entries: list[Entry] = []
    for row, col, direction, answer, clue, display in reading:
        if (row, col) not in starts:
            starts[(row, col)] = number
            number += 1
        entries.append(
            Entry(
                number=starts[(row, col)],
                answer=answer,
                clue=clue,
                row=row,
                col=col,
                direction=direction,
                display=display,
            )
        )

    if len(entries) < 3:
        raise ValueError("Could not interlock enough words for a crossword.")
    return Crossword(grid=grid, entries=entries, language=language, skipped=skipped)


def entry_cells(entry: Entry, rtl: bool) -> list[tuple[int, int]]:
    d_row, d_col = _delta(entry.direction, rtl)
    return [
        (entry.row + i * d_row, entry.col + i * d_col) for i in range(len(entry.answer))
    ]
