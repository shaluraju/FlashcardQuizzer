# FlashcardQuizzer

FlashcardQuizzer is a Python command-line application for studying JSON
flashcards. It supports sequential, random, and adaptive study modes, validates
deck input, gives immediate color-coded feedback in interactive terminals, and
shows a summary of the session.

## Requirements

- Python 3.10 or newer
- Standard library for running the application
- `pytest`, `pytest-cov`, `black`, `flake8`, and `mypy` for development checks

Install development tools from this directory:

```bash
python -m pip install -r requirements.txt
```

## Run a quiz

From `project/starter`, run:

```bash
python main.py -f data/glossary.json -m sequential
python main.py -f data/python_basics.json -m random
python main.py -f data/python_basics.json -m adaptive
```

Use `--help` to see all options. The `--stats` option shows the final summary
and is enabled by default; `--no-stats` hides it. During a quiz, type `exit` or
press Ctrl+C to stop. Adaptive mode returns to missed questions and repeats
them until they are answered correctly. It also prioritizes cards missed in
earlier sessions. History is stored in `missed_terms.json` beside the app and
is ignored by Git.

## Deck format

The loader accepts either a list of cards or a wrapper object with a `cards`
list. Both lowercase and title-case key pairs are accepted:

```json
[
  {"front": "HTTP", "back": "Hypertext Transfer Protocol"}
]
```

```json
{
  "cards": [
    {"Front": "HTTP", "Back": "Hypertext Transfer Protocol"}
  ]
}
```

Decks belong in `data/`. The loader rejects paths outside that directory,
malformed JSON, invalid cards, files larger than 10 MB, and decks larger than
10,000 source cards. Duplicate cards are removed after case-folding and
whitespace normalization. Cards with the same normalized front and different
answers are rejected as ambiguous.

## Architecture

`main.py` parses CLI options and wires dependencies. `utils/data_loader.py`
validates JSON and creates stable card IDs. The `QuizMode` abstract base class
defines the Strategy Pattern contract; sequential, random, and adaptive modes
implement it. `StrategyFactory` chooses a mode. `QuizEngine` owns grading and
session history, while `ConsoleUI` handles prompts, feedback, and the summary.
The engine and UI use small interfaces so tests can supply fake input and
history storage.

## Test and quality checks

Run tests and create an HTML coverage report with:

```bash
python -m pytest tests/ --cov=. --cov-report=html
```

The current test suite has 101 passing tests, 98% coverage across the
application modules, and 99% overall coverage with `--cov=.`. Quality checks:

```bash
python -m black --check .
python -m flake8 .
python -m mypy .
```

## Project documentation

- `docs/architecture.md` — module responsibilities, contracts, diagrams, and
  testing guidance
- `docs/ai_edit_log.md` — AI prompts, implementation decisions, and lessons
- `docs/project_report.md` — project report draft
- `docs/coverage_report.md` — checked-in test coverage summary
- `docs/report_template.md` — report requirements and structure
- `docs/design_patterns.md` — pattern notes
