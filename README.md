# Large-print puzzle books

Make a printable puzzle book with solutions: word search, crossword, sudoku, and mazes. The letters stay large, and the word lists keep the letters people actually read.

Spanish keeps Ñ and accents. German keeps Ä, Ö, Ü, and ẞ. Arabic pages run right to left, with each grid letter in its own cell. Japanese word searches use the characters of each word.

This is a local command-line tool, a Claude skill, and a small MCP server. It does not upload books or talk to a store.

## Why this exists

Most free puzzle makers either strip accents, skip Arabic and Japanese, or print one worksheet at a time. Large-print books for older readers, classrooms, and language practice need the real letters, a solution section, and a page size that prints cleanly.

## Install

Python 3.10 or newer.

The package is not on PyPI yet. Install from git:

```bash
pip install "git+https://github.com/mohamednaisa-dev/largeprint-puzzles.git"
```

The package bundles Sawarabi Gothic for Japanese and Noto Naskh Arabic for Arabic, both under the SIL Open Font License. Latin text uses DejaVu Sans, Liberation Sans, Noto Sans, or Arial when one of those is installed. A book loads only the fonts for its own language. `fonts-noto-cjk` is not required, and its CJK collection files are skipped when the PDF library cannot open them.

If a required font cannot be loaded, the command stops and says which language is missing a font.

## Make a book

```bash
largeprint-puzzles book \
  --title "Garden Puzzles" \
  --language en \
  --theme garden \
  --difficulty medium \
  --count 2 \
  --kinds wordsearch,sudoku,maze,crossword \
  --paper letter \
  -o garden-puzzles.pdf
```

Arabic book on A4:

```bash
largeprint-puzzles book --title "حديقة" --language ar --paper a4 --count 1 -o arabic-garden.pdf
```

Custom words, one `word|clue` per line:

```bash
largeprint-puzzles book --language en --words examples/garden-words.txt --kinds wordsearch,crossword -o custom.pdf
```

The command prints JSON with the page count and any words it could not place. Solutions are at the back. Print at 100% scale.

Languages: `en`, `es`, `de`, `fr`, `ja`, `ar`.

## Claude Code

Install the package first, then add the plugin from this repository:

```bash
claude plugin marketplace add mohamednaisa-dev/largeprint-puzzles
claude plugin install largeprint-puzzles@largeprint-puzzles
```

Or copy the skill:

```bash
mkdir -p ~/.claude/skills/largeprint-puzzles
cp skills/largeprint-puzzles/SKILL.md ~/.claude/skills/largeprint-puzzles/SKILL.md
```

Then ask: "Make a large-print Arabic word search book about the garden, with solutions."

## Claude Desktop and other MCP clients

```json
{
  "mcpServers": {
    "largeprint-puzzles": {
      "command": "largeprint-puzzles",
      "args": ["mcp"]
    }
  }
}
```

Tools:

- `make_puzzle_book` writes a PDF and returns the page count.
- `list_puzzle_options` lists languages, themes, and puzzle types.

## Sample

A short English book is in [`examples/garden-sample.pdf`](examples/garden-sample.pdf). It contains a word search, a sudoku, a maze, a crossword, and the solutions.

![English large-print word search](docs/previews/english-wordsearch.png)

![Spanish sudoku with wrapped instructions](docs/previews/spanish-sudoku.png)

![Arabic large-print word search](docs/previews/arabic-wordsearch.png)

![Japanese crossword](docs/previews/japanese-crossword.png)

## What it checks

- Every placed word-search word can be read back from the grid.
- Every sudoku has exactly one solution.
- Every maze has a path from the entrance to the exit.
- Crossword letters agree wherever two words cross.

## Limits

- A crossword may leave out a word that does not interlock. The JSON result lists skipped words.
- Arabic grids use separate letters, not joined handwriting.
- Japanese crossword clues are the short built-in hints, not a full published-style puzzle.
- This tool does not compute a cover or a spine.

## Development

```bash
python3 -m pip install -e ".[dev]"
python3 -m pytest -q
```

GitHub Actions runs the same tests on each push and pull request. PyPI publishing is described in [PUBLISHING.md](PUBLISHING.md) and is not enabled for ordinary pushes.

## License

MIT. See [LICENSE](LICENSE).

## Suggested GitHub topics

`puzzle-book`, `large-print`, `word-search`, `sudoku`, `crossword`, `maze`, `arabic`, `japanese`, `pdf`, `mcp`, `claude-skill`, `printable`
