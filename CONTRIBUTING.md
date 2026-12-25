# Contributing

Thanks for helping. This project makes large-print puzzle books.

## Setup

```bash
python3 -m pip install -e ".[dev]"
python3 -m pytest -q
```

You need Python 3.10 or newer, plus fonts that cover the language you are testing. On Debian or Ubuntu:

```bash
sudo apt-get install fonts-noto-core fonts-noto-cjk
```

## What to change

- Keep the generators deterministic for a given seed.
- Keep Spanish accents and Ñ, German umlauts and ẞ, Arabic letters, and Japanese characters intact.
- A sudoku must have exactly one solution. A maze must have a path from start to finish. Every placed word-search word must be readable in the grid.
- Add or update a test when you change a generator or the PDF layout.

## Pull requests

Describe the puzzle type and language you changed, and say how you checked the PDF. Do not commit generated books unless they are small samples under `examples/`.
