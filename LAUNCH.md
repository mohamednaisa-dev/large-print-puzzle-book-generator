# Launch plan

Sourceproof is useful only if people who already ask an assistant to quote a file can install it in one step. Do these in order.

## Before posting

1. Rename the GitHub repository to `sourceproof` if the owner agrees. The current name describes a different project.
2. Publish `sourceproof` to PyPI so `uvx sourceproof` works without a git URL.
3. Tag `v0.1.0` and attach the sample report from `examples/`.
4. Add the GitHub topics listed in the README.

## Where to submit

- [punkpeye/awesome-mcp-servers](https://github.com/punkpeye/awesome-mcp-servers) under a documentation or search section. Follow that list's pull request rules.
- [wong2/awesome-mcp-servers](https://github.com/wong2/awesome-mcp-servers) and [mcpservers.org](https://mcpservers.org).
- [hesreallyhim/awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code). That list is curated; open the submission issue they ask for rather than a drive-by pull request.
- [travisvn/awesome-claude-skills](https://github.com/travisvn/awesome-claude-skills).
- The official [MCP Registry](https://github.com/modelcontextprotocol/registry) once the package is on PyPI.
- [Glama MCP directory](https://glama.ai/mcp/servers).
- Agent Skills directories that accept a public `SKILL.md`, including listings that index GitHub skills.

## Posts

Write one concrete post, with the sample report, not a feature list.

- Show HN: "Show HN: Sourceproof – check whether a quote is actually in the PDF".
- r/ClaudeAI and r/ClaudeCode: lead with the failure mode (a quote that looks right and is not in the file) and the one-line install.
- r/LocalLLaMA if the post stays about local checking, not a product pitch.

Link the open Claude Code reports of fabricated quotes only as context, and do not imply those issues are fixed by this tool:

- https://github.com/anthropics/claude-code/issues/21065
- https://github.com/anthropics/claude-code/issues/57861

## After launch

- Answer install issues within a day.
- Add a failing example from each real false positive to the test suite.
- Publish to PyPI from a tagged release so installs stay reproducible.

## Repository note

`main` also contains the large-print puzzle book generator. Launch Sourceproof on its own merits. If the owner wants one product per repository, move Sourceproof to a repository named `sourceproof` and leave the puzzle generator where it is.
