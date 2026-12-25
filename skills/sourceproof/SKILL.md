---
name: sourceproof
description: Checks that quoted passages in a draft actually appear in the source files. Use when a draft, summary, or answer quotes a PDF, Word file, transcript, or notes, and before presenting any sentence as a verbatim quote.
license: MIT
compatibility: Requires Python 3.10+ and the sourceproof command on PATH
---

# Sourceproof

Use this skill whenever a draft quotes a source. A model can put a plausible sentence in quotation marks even when the file does not contain it. Do not trust a quote until the checker has compared it with the file.

## Steps

1. Collect the draft text and the source files or folders. Sources may be PDF, DOCX, Markdown, text, CSV, or HTML.
2. Run the checker. Prefer the installed command:

```bash
sourceproof check draft.md --sources sources/ --format text
```

If the command is not installed:

```bash
uvx --from git+https://github.com/mohamednaisa-dev/large-print-puzzle-book-generator.git sourceproof check draft.md --sources sources/
```

3. Read every verdict:
   - `EXACT` or `SAME WORDS`: the passage is in the source. You may keep the quotation marks.
   - `ALTERED`: the source has a close passage with different words. Replace the quote with the closest passage, or remove the quotation marks and paraphrase.
   - `NOT FOUND`: the passage is not in the sources. Remove the quotation marks or quote a real sentence.
4. Show the user the checker output when any quote failed. Do not rewrite a failed quote and call it verbatim without running the checker again.

## One passage

```bash
sourceproof quote "Members may borrow up to eight books for three weeks." --sources handbook.txt
```

Exit code 0 means every checked quote was found. Exit code 1 means at least one quote was altered or missing.
