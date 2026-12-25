"""Build a complete large-print puzzle book."""

from __future__ import annotations

from dataclasses import dataclass, field

from .crossword import generate_crossword
from .languages import get_language
from .maze import generate_maze
from .pdf import BookCanvas
from .sudoku import generate_sudoku
from .themes import theme_entries
from .wordsearch import generate_wordsearch

PUZZLE_TYPES = ("wordsearch", "crossword", "sudoku", "maze")


@dataclass
class BookSpec:
    title: str
    language: str = "en"
    paper: str = "letter"
    theme: str = "garden"
    difficulty: str = "medium"
    seed: int = 1
    kinds: list[str] = field(default_factory=lambda: ["wordsearch", "sudoku", "maze", "crossword"])
    count: int = 2  # how many of each kind
    words: list[tuple[str, str]] | None = None


def _best_crossword(entries, language, seed: int):
    best = None
    for offset in range(8):
        candidate = generate_crossword(entries, language, seed=seed + offset, size=13)
        if best is None or len(candidate.entries) > len(best.entries):
            best = candidate
    return best


def build_book(spec: BookSpec, output: str) -> dict:
    language = get_language(spec.language)
    if spec.difficulty not in {"easy", "medium", "hard"}:
        raise ValueError("difficulty must be easy, medium, or hard")
    if spec.count < 1 or spec.count > 20:
        raise ValueError("count must be between 1 and 20")
    kinds = []
    for kind in spec.kinds:
        if kind not in PUZZLE_TYPES:
            raise ValueError(f"Unknown puzzle type {kind!r}.")
        kinds.append(kind)
    if not kinds:
        raise ValueError("Choose at least one puzzle type.")

    entries = spec.words or theme_entries(spec.theme, language.code)
    words = [word for word, _clue in entries]

    book = BookCanvas(output, spec.paper, language, spec.title)
    subtitle = f"{language.native_name} · {spec.difficulty}"
    book.title_page(subtitle)

    made: list[tuple[str, object]] = []
    number = 1
    skipped: list[str] = []
    for kind in kinds:
        for index in range(spec.count):
            seed = spec.seed + number * 17 + index
            if kind == "wordsearch":
                puzzle = generate_wordsearch(words, language, difficulty=spec.difficulty, seed=seed)
                skipped.extend(puzzle.skipped)
                book.wordsearch_page(puzzle, number, solution=False, difficulty=spec.difficulty)
            elif kind == "crossword":
                puzzle = _best_crossword(entries, language, seed)
                skipped.extend(puzzle.skipped)
                book.crossword_page(puzzle, number, solution=False)
            elif kind == "sudoku":
                puzzle = generate_sudoku(difficulty=spec.difficulty, seed=seed)
                book.sudoku_page(puzzle, number, solution=False)
            else:
                puzzle = generate_maze(difficulty=spec.difficulty, seed=seed)
                book.maze_page(puzzle, number, solution=False)
            made.append((kind, puzzle))
            number += 1

    book.section_page(language.solutions)
    for index, (kind, puzzle) in enumerate(made, start=1):
        if kind == "wordsearch":
            book.wordsearch_page(puzzle, index, solution=True, difficulty=spec.difficulty)  # type: ignore[arg-type]
        elif kind == "crossword":
            book.crossword_page(puzzle, index, solution=True)  # type: ignore[arg-type]
        elif kind == "sudoku":
            book.sudoku_page(puzzle, index, solution=True)  # type: ignore[arg-type]
        else:
            book.maze_page(puzzle, index, solution=True)  # type: ignore[arg-type]

    # KDP interiors need an even page count. A blank page is cheaper than a rejection.
    if book.page_no % 2 == 1:
        book.new_page()
    pages = book.page_no
    book.save()
    return {
        "output": output,
        "pages": pages,
        "puzzles": len(made),
        "language": language.code,
        "skipped": skipped,
    }
