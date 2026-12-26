# Flashcard Quizzer: Project Starter

This is the starter for **The Flashcard Quizzer**, a command-line application that loads flashcards from a JSON file and quizzes you in sequential, random, or adaptive mode. The initial application layer and pytest suite are implemented; the next phase is reviewing and extending coverage.

The full specification (functional requirements, design patterns, required tests, and Definition of Done) is on the project's **Instructions** page in the classroom. This README explains what the starter gives you and how to get going.

## What's in the starter

```
starter/
├── main.py                 # CLI entry point
├── data/                   # Sample flashcard decks
│   ├── glossary.json       # Array format: [{"front": ..., "back": ...}]
│   └── python_basics.json  # Object format: {"cards": [...]}
├── utils/                  # Loader, engine, strategies, UI, stats, history
├── tests/                  # Unit and integration pytest suite
├── docs/
│   ├── architecture.md     # Modules, interfaces, diagrams, testing plan
│   ├── ai_edit_log.md      # AI interaction log (required, 5+ entries)
│   ├── report_template.md  # Final report template (required, 1,000-1,500 words)
│   └── design_patterns.md  # Pattern reference
├── ai_guidance/            # Prompting and code review guides
├── .claude/                # Claude Code configuration and slash commands
└── requirements.txt        # Quality tools: pytest, black, flake8, mypy, ...
```

The application uses the standard library at runtime. Pytest and pytest-cov are listed in `requirements.txt` for development and coverage reporting.

The two sample decks use the two JSON formats your loader must support. You can add your own decks to `data/`.

## Getting started

1. **Install the quality tools.**

   In the provided workspace:
   ```bash
   cd /voc/work/project/starter
   python -m pip install -r requirements.txt
   ```

   On your own computer, create and activate a virtual environment first, then install:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   python -m pip install -r requirements.txt
   ```

2. **Run a quiz** from this folder:

   ```bash
   python main.py --mode sequential --file data/glossary.json
   python main.py --mode random --file data/python_basics.json
   python main.py --mode adaptive --file data/python_basics.json
   ```

   Adaptive history is stored locally in `missed_terms.json` and is ignored by Git.

## When you're done

These commands should work (the flags are part of the specification):

```bash
python main.py --help
python main.py --mode sequential --file data/glossary.json
python main.py -m adaptive -f data/python_basics.json
```

Run the pytest suite and coverage report with:

```bash
python -m pytest --cov=utils --cov=main --cov-report=html   # target: >80% coverage
python -m black --check .
python -m flake8 .
python -m mypy .
```

## What to submit

Check the Instructions page and the rubric for the full list. In short:

- Your complete source code, the `tests/` suite, and the `data/` decks
- `docs/ai_edit_log.md` with at least 5 detailed AI interactions
- The final report, written from `docs/report_template.md` (1,000-1,500 words)
- This README, rewritten to describe **your** application: features, setup, and usage examples

## License

[License](../../LICENSE.txt)
