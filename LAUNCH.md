# Launch plan

The repository is new. The goal is for teachers, families, and people who make large-print books to find it, run one command, and print a page.

Suggested repository name: `largeprint-puzzles`. The current name, `large-print-puzzle-book-generator`, also works. Rename on GitHub if you want the shorter name, then update the install URLs in the README.

## Before posting

1. Publish `largeprint-puzzles` to PyPI so `pip install largeprint-puzzles` works.
2. Tag `v0.1.0`.
3. Add the GitHub topics listed in the README.
4. Confirm the sample PDF opens and the Arabic and Japanese pages show the right letters.

## Where to list it

- [punkpeye/awesome-mcp-servers](https://github.com/punkpeye/awesome-mcp-servers): open a pull request under a games or productivity section. Say it is a local stdio server, no API key.
- [hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code): submit the skill and plugin.
- [travisvn/awesome-claude-skills](https://github.com/travisvn/awesome-claude-skills)
- Official MCP Registry: publish the server metadata after the PyPI package exists. Follow the registry's current publish steps.
- skills.sh / SkillNest: submit the skill folder after the repo is public.
- MCP directories that accept a GitHub URL, such as mcpservers.org and Glama, if their submission form is open.

Do not paste the same announcement into every list on the same day. List it where the install command is checked.

## Reddit

r/ClaudeAI, r/ClaudeCode, r/mcp, and a teacher or large-print community if the rules allow a free tool.

Title: I made a free large-print puzzle book generator that keeps Arabic, Japanese, and accents

Draft:

> I wanted a puzzle book I could print for someone who needs large letters, including Arabic and Japanese, without stripping Ñ or ü.
>
> largeprint-puzzles writes a PDF with word searches, crosswords, sudoku, mazes, and the solutions at the back. It runs locally. There is a CLI, a Claude skill, and an MCP server.
>
> Spanish keeps accents. German keeps umlauts and ẞ. Arabic pages are right to left.
>
> pip install from the repo for now: https://github.com/mohamednaisa-dev/large-print-puzzle-book-generator
>
> If a word will not fit, the command says so instead of dropping it silently.

## Hacker News

Title: Show HN: Large-print puzzle books in Arabic, Japanese, and accented Latin

Draft:

> Large-print puzzle books are still awkward to generate if the solver reads Arabic, Japanese, or Spanish. Most makers fold ñ into n and skip right-to-left grids.
>
> This is a small MIT-licensed generator. One command writes a PDF with word searches, crosswords, sudoku, mazes, and solutions. It also ships as a Claude skill and a local MCP server, so you can ask for the book in plain language.
>
> It is not a publishing service. It writes a file you print yourself.

## X

Draft:

> Free large-print puzzle books: word search, crossword, sudoku, mazes, solutions included.
> Arabic RTL, Japanese, and Spanish/German accents stay intact.
> CLI + Claude skill + MCP. MIT.
> https://github.com/mohamednaisa-dev/large-print-puzzle-book-generator

Post one sample page image with the text. A grid is easier to trust than a description.

## After launch

- Answer issues with a sample command and the PDF page that failed.
- Add one theme when someone asks for a classroom list.
- Publish to PyPI before asking people to `pip install largeprint-puzzles`.
