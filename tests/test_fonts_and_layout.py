from pathlib import Path

from largeprint_puzzles.book import BookSpec, build_book
from largeprint_puzzles.crossword import generate_crossword
from largeprint_puzzles.fonts import FontError, _can_load, font_for
from largeprint_puzzles.languages import get_language
from largeprint_puzzles.pdf import BookCanvas
from largeprint_puzzles.themes import theme_entries


def test_latin_book_does_not_require_japanese_font(tmp_path: Path):
    output = tmp_path / "en.pdf"
    build_book(BookSpec(title="Garden", language="en", count=1, kinds=["sudoku"]), str(output))
    assert output.read_bytes().startswith(b"%PDF")


def test_bundled_fonts_load():
    assert font_for("japanese")
    assert font_for("arabic")
    bundled = Path(__file__).resolve().parents[1] / "src" / "largeprint_puzzles" / "fonts"
    assert _can_load(str(bundled / "SawarabiGothic-Regular.ttf"))
    assert _can_load(str(bundled / "NotoNaskhArabic-Regular.ttf"))


def test_unloadable_font_is_rejected(tmp_path: Path):
    fake = tmp_path / "NotoSansCJK-Regular.otf"
    fake.write_bytes(b"OTTO not a truetype font")
    assert _can_load(str(fake)) is False


def test_missing_font_message(monkeypatch):
    import largeprint_puzzles.fonts as fonts

    monkeypatch.setattr(fonts, "_REGISTERED", {})
    monkeypatch.setattr(fonts, "_first_loadable", lambda paths, script: None)
    try:
        fonts.font_for("japanese")
    except FontError as exc:
        assert "Japanese" in str(exc)
        assert "Noto Sans CJK" in str(exc)
    else:
        raise AssertionError("expected FontError")


def test_japanese_and_arabic_crosswords_are_large_enough():
    for code in ("ja", "ar"):
        lang = get_language(code)
        puzzle = generate_crossword(theme_entries("garden", code), lang, seed=3, size=13)
        assert len(puzzle.entries) >= 7
        used_rows = {r for r in range(puzzle.rows) for c in range(puzzle.cols) if puzzle.grid[r][c]}
        used_cols = {c for r in range(puzzle.rows) for c in range(puzzle.cols) if puzzle.grid[r][c]}
        assert max(used_rows) - min(used_rows) + 1 >= 7
        assert max(used_cols) - min(used_cols) + 1 >= 7


def test_long_sudoku_instructions_wrap(tmp_path: Path):
    lang = get_language("es")
    canvas = BookCanvas(str(tmp_path / "wrap.pdf"), "letter", lang, "Prueba")
    canvas.new_page()
    bottom = canvas._wrapped(lang.how_sudoku, 700, 13)
    assert bottom < 700
    canvas.save()


def test_japanese_sudoku_keeps_digits(tmp_path: Path):
    output = tmp_path / "ja.pdf"
    build_book(
        BookSpec(title="にわ", language="ja", count=1, kinds=["sudoku"], difficulty="easy"),
        str(output),
    )
    import subprocess

    text = subprocess.check_output(["pdftotext", str(output), "-"], text=True)
    assert "1" in text and "9" in text
