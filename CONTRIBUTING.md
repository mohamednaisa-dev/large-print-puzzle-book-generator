# Contributing

This repository contains two tools: Sourceproof, which checks quotes against source files, and the large-print puzzle book generator that is already on `main`.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Puzzle PDF tests also need fonts. On Debian or Ubuntu:

```bash
sudo apt-get install fonts-noto-core fonts-noto-cjk
```

## Sourceproof

- False positives: a real quote marked altered or missing because of PDF line breaks, columns, or punctuation.
- New source formats, if they can be read locally without a network call.
- Keep the checker local. It should not upload documents or call a model.

## Puzzle books

- Keep the generators deterministic for a given seed.
- Keep Spanish accents and Ñ, German umlauts and ẞ, Arabic letters, and Japanese characters intact.
- A sudoku must have exactly one solution. A maze must have a path from start to finish. Every placed word-search word must be readable in the grid.

## Pull requests

1. Add or update a test that fails before your change and passes after it.
2. Run `pytest`.
3. Describe the user-visible change in the pull request.

Do not attach private documents. Do not commit generated books unless they are small samples under `examples/`.
