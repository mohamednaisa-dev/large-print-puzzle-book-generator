---
name: largeprint-puzzles
description: Make a large-print puzzle book PDF with solutions. Use when the user asks for a word search, crossword, sudoku, maze, puzzle book, large-print puzzles, or printable puzzles in English, Spanish, German, French, Japanese, or Arabic.
license: MIT
---

# Large-print puzzle books

Make printable puzzle books with this repository's CLI. Do not invent a grid by hand.

## Setup

From the repository root, or after `pip install "git+https://github.com/mohamednaisa-dev/largeprint-puzzles.git"`:

```bash
python3 -m pip install reportlab arabic-reshaper python-bidi
```

The command is `largeprint-puzzles`. If it is not on PATH, run `PYTHONPATH=src python3 -m largeprint_puzzles`.

Japanese and Arabic fonts are bundled. A missing font stops the command with a message naming the language. Do not install `fonts-noto-cjk` just to make a book.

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
  --seed 1 \
  -o garden-puzzles.pdf
```

Languages: `en`, `es`, `de`, `fr`, `ja`, `ar`.
Paper: `letter` or `a4`.
Difficulty: `easy`, `medium`, `hard`.
Themes: `garden`, `kitchen`.

Spanish keeps Ñ and accents. German keeps Ä, Ö, Ü, and ẞ. Arabic pages run right to left. Japanese word searches use the characters of each word.

## Custom words

Write a UTF-8 file with one entry per line:

```text
ROSE|A flower that often has thorns
SEED|What a plant grows from
LEAF|A green blade on a stem
```

Then add `--words words.txt`. A crossword needs clues. A word search can use the word alone.

## After the PDF exists

1. Tell the user the path, the page count, and any words the generator skipped.
2. Solutions are at the back of the book.
3. Print at 100% scale, not "fit to page".
4. Do not claim the book is uploaded or published anywhere.
