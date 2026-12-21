# Contributing to WortWerk

Thanks for your interest in WortWerk! Contributions of all sizes are
welcome, especially:

- **Vocabulary corrections** — a wrong article or plural is a bug. Please
  open a vocabulary-suggestion issue with the correct form and, if you can,
  a dictionary reference.
- **New words** — everyday A1–B1 nouns with article, plural, English
  meaning, level, and a natural example sentence.
- **Code** — bug fixes, new quiz modes, and better scheduling.

## Getting started

```bash
git clone https://github.com/Sochjvmbcht/wortwerk.git
cd wortwerk
pip install -e .
python -m unittest discover -s tests -v
```

WortWerk has no runtime dependencies and targets Python 3.10+. Please keep
it that way unless there is a very good reason.

## Guidelines

- Keep core logic (answer checking, scheduling, deck handling) separate
  from the CLI so it stays unit-testable.
- Add or update tests for behaviour you change.
- For vocabulary, double-check the article and plural against a dictionary
  (for example Duden or DWDS) before submitting.
- Example sentences should be natural, everyday German at the word's level.

## Pull requests

1. Fork the repository and create a branch for your change.
2. Make sure `python -m unittest discover -s tests` passes.
3. Describe what you changed and why in the pull request.

By contributing, you agree that your contributions will be licensed under
the project's [MIT License](LICENSE).
