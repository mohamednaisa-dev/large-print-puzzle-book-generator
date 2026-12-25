from largeprint_puzzles.crossword import entry_cells, generate_crossword
from largeprint_puzzles.languages import get_language, normalize_word
from largeprint_puzzles.maze import generate_maze
from largeprint_puzzles.sudoku import count_solutions, generate_sudoku
from largeprint_puzzles.themes import theme_entries
from largeprint_puzzles.wordsearch import generate_wordsearch


def test_spanish_keeps_enye_and_accents():
    lang = get_language("es")
    assert normalize_word("jardín", lang) == "JARDÍN"
    assert normalize_word("niño", lang) == "NIÑO"


def test_german_keeps_umlaut_and_sharp_s():
    lang = get_language("de")
    assert normalize_word("Blüte", lang) == "BLÜTE"
    assert normalize_word("Straße", lang) == "STRAẞE"


def test_arabic_strips_marks_and_normalizes_alef():
    lang = get_language("ar")
    assert normalize_word("أَهْل", lang) == "اهل"


def test_wordsearch_places_every_word():
    lang = get_language("en")
    words = [word for word, _ in theme_entries("garden", "en")]
    puzzle = generate_wordsearch(words, lang, difficulty="medium", seed=3)
    assert len(puzzle.placements) == len(words)
    for placement in puzzle.placements:
        assert puzzle.word_at(placement) == placement.word


def test_arabic_and_japanese_wordsearch():
    for code in ("ar", "ja", "es", "de"):
        lang = get_language(code)
        words = [word for word, _ in theme_entries("garden", code)]
        puzzle = generate_wordsearch(words, lang, difficulty="easy", seed=4)
        assert puzzle.placements
        for placement in puzzle.placements:
            assert puzzle.word_at(placement) == placement.word


def test_sudoku_has_one_solution_and_matches():
    puzzle = generate_sudoku(difficulty="easy", seed=2)
    assert count_solutions(puzzle.puzzle) == 1
    for r in range(9):
        for c in range(9):
            if puzzle.puzzle[r][c]:
                assert puzzle.puzzle[r][c] == puzzle.solution[r][c]
    assert all(sorted(row) == list(range(1, 10)) for row in puzzle.solution)


def test_maze_solution_follows_open_walls():
    maze = generate_maze(difficulty="easy", seed=5)
    assert maze.walls[0][0][0] is False
    assert maze.walls[maze.rows - 1][maze.cols - 1][2] is False
    assert maze.solution[0] == maze.start
    assert maze.solution[-1] == maze.finish
    deltas = {(-1, 0): 0, (0, 1): 1, (1, 0): 2, (0, -1): 3}
    for (r1, c1), (r2, c2) in zip(maze.solution, maze.solution[1:]):
        direction = deltas[(r2 - r1, c2 - c1)]
        assert maze.walls[r1][c1][direction] is False


def test_crossword_letters_agree_at_crossings():
    lang = get_language("es")
    puzzle = generate_crossword(theme_entries("kitchen", "es"), lang, seed=6)
    assert len(puzzle.entries) >= 3
    for entry in puzzle.entries:
        letters = "".join(puzzle.grid[r][c] or "" for r, c in entry_cells(entry, lang.rtl))
        assert letters == entry.answer


def test_arabic_crossword_across_runs_right_to_left():
    lang = get_language("ar")
    puzzle = generate_crossword(theme_entries("garden", "ar"), lang, seed=7)
    across = [entry for entry in puzzle.entries if entry.direction == "across"]
    assert across
    entry = across[0]
    cells = entry_cells(entry, rtl=True)
    assert cells[0][1] >= cells[-1][1]
