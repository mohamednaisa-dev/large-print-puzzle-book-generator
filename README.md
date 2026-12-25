# Sourceproof

Check that every quote in a draft actually appears in the source files.

Assistants often put a fluent sentence in quotation marks even when the PDF, transcript, or handbook does not contain it. Sourceproof compares each quote with the files on your computer and labels it **exact**, **same words**, **altered**, or **not found**. Nothing is uploaded.

Suggested repository name: `sourceproof`. The current GitHub name still describes an earlier idea.

## Install

Python 3.10 or newer.

```bash
pip install "sourceproof @ git+https://github.com/mohamednaisa-dev/large-print-puzzle-book-generator.git"
```

After the package is published:

```bash
pip install sourceproof
```

Or run it without a permanent install:

```bash
uvx --from git+https://github.com/mohamednaisa-dev/large-print-puzzle-book-generator.git sourceproof --help
```

## Check a draft

```bash
sourceproof check examples/draft.md --sources examples/handbook.txt
```

Sample output from that command:

```text
line 3: EXACT  “The reading room closes at 6 pm on Fridays.”  in examples/handbook.txt
line 5: ALTERED  “Members may borrow up to ten books for three weeks.”  in examples/handbook.txt
    closest: “Members may borrow up to eight books for three weeks.”
    Closest passage differs (94% similar).
line 7: NOT FOUND  “The library will stay open all night during exams.”
    No source contains this passage.
line 9: EXACT  “يحق للعضو استعارة ثمانية كتب لمدة ثلاثة أسابيع.”  in examples/handbook.txt
4 quotes: 2 exact, 0 same words, 1 altered, 1 not found
```

The command exits `0` when every quote was found, and `1` when any quote was altered or missing.

Write a report you can open in a browser:

```bash
sourceproof check examples/draft.md --sources examples/handbook.txt --format html --output report.html
```

A saved copy of that report is in [examples/sample-report.html](examples/sample-report.html).

![Sample Sourceproof report showing exact, altered, and missing quotes](examples/sample-report.png)

Check one passage:

```bash
sourceproof quote "The reading room closes at 6 pm on Fridays." --sources examples/handbook.txt
```

## What it reads

| Source | How it is read |
| --- | --- |
| `.txt`, `.md`, `.csv`, `.html`, `.json` | As text |
| `.docx` | Paragraph text from the Word file |
| `.pdf` | Text extracted page by page |

A folder is searched for those file types. Hidden folders and dependency directories are skipped.

The checker ignores differences that do not change the words: line breaks, end-of-line hyphens, curly quotes, dashes, letter case, and Arabic diacritics. A changed word is reported as altered, with the closest passage from the source. Quotes shorter than four words are skipped, because they are usually titles or scare quotes.

Ellipses split a quote into parts. Each part must appear, in order, in the same source.

## Claude Code

Copy the skill:

```bash
mkdir -p ~/.claude/skills
cp -R skills/sourceproof ~/.claude/skills/sourceproof
```

Or add this repository as a plugin marketplace, then install the plugin:

```text
/plugin marketplace add mohamednaisa-dev/large-print-puzzle-book-generator
/plugin install sourceproof@sourceproof
```

The skill tells the assistant to run the checker before it presents a sentence as a verbatim quote.

## Claude Desktop and other MCP clients

Add a local server. It reads files you name and makes no network requests.

```json
{
  "mcpServers": {
    "sourceproof": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/mohamednaisa-dev/large-print-puzzle-book-generator.git",
        "sourceproof",
        "mcp"
      ]
    }
  }
}
```

On macOS the Claude Desktop config is `~/Library/Application Support/Claude/claude_desktop_config.json`. On Windows it is `%APPDATA%\Claude\claude_desktop_config.json`.

Tools:

- `check_draft` — check every quotation in a draft
- `check_quote` — check one passage

## Limits

- It checks the sources you pass in. A real quote from a file you did not include is reported as not found.
- Scanned PDFs with no text layer cannot be checked until they are OCR'd.
- A translated quote will not match the original-language source.
- It verifies that the words appear. It does not decide whether the quote supports the surrounding claim.

## Development

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

## GitHub topics

`quote-verification`, `citations`, `grounding`, `hallucination`, `pdf`, `docx`, `mcp`, `mcp-server`, `agent-skills`, `claude-code`, `claude-skill`


## Also in this repository

`main` already contains a separate large-print puzzle book generator (`largeprint-puzzles`). Installing this package also installs that command. Its usage is unchanged: `largeprint-puzzles book --help`.

## License

MIT. See [LICENSE](LICENSE).
