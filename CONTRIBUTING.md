# Contributing

Thanks for helping improve Sourceproof.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

## What to work on

- False positives: a real quote marked altered or missing because of PDF line breaks, columns, or punctuation.
- New source formats, if they can be read locally without a network call.
- Clearer reports.

Please keep the checker local. It should not upload documents or call a model.

## Pull requests

1. Add or update a test that fails before your change and passes after it.
2. Run `pytest`.
3. Describe the user-visible change in the pull request.

## Reporting a bad verdict

Include the quote, a short excerpt of the source, and the verdict you expected. Do not attach private documents.
