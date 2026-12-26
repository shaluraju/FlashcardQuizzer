# AI-Assisted Development Project Report

**Student Name:** Shalemuraju Katari

**Project Title:** FlashcardQuizzer

**Date:** 2026-Dec-26

## Executive Summary

I built FlashcardQuizzer as a Python command-line app for practicing flashcards
from JSON files. A learner can choose sequential, random, or adaptive mode,
answer each card in the terminal, and see immediate feedback followed by a
summary of question count, accuracy, and missed terms. Adaptive mode keeps
missed card IDs in a local JSON file so the next session can prioritize them.

I used AI to plan the module boundaries and create the first implementation,
then steered it when the result did not match the requirements I had in mind.
For example, I called out path traversal and unbounded deck size, tried the
quiz and found that an extra space inside an answer was marked wrong, and
asked for clearer color-coded feedback. Later, I reviewed the test suite and
identified important behavior that was not being checked despite the existing
coverage. I supplied detailed test scenarios and expected outcomes, then asked
the AI to fix the failures without weakening the tests. The expanded suite now
reports 101 passing tests at 98% line coverage. Black, flake8, and mypy pass.

## Project Overview

### Problem Statement

I wanted a simple way to practice terms and definitions from a file without
needing a separate study service or graphical app. A plain list of flashcards
is easy to make, but it does not automatically quiz the learner, track missed
terms, or vary the order between sessions.

### Solution Approach

The app is written for Python 3.10+ and uses the standard library at runtime.
It reads either a JSON array of cards or an object containing a `cards` array.
Cards can use the starter decks' lowercase `front`/`back` keys or the
`Front`/`Back` keys from the specification. The loader validates the deck,
limits files to 10 MB and decks to 10,000 cards, and rejects paths that escape
the application's `data/` directory.

I kept the program in separate modules for loading, models, answer checking,
selection strategies, history, the quiz engine, statistics, and terminal I/O.
The three quiz modes implement a shared `SelectionStrategy` interface, while a
factory maps the CLI mode to the chosen strategy. The engine coordinates the
session through small UI and history interfaces, which lets tests use fake
input and storage rather than a real terminal or persistent file.

### Final Features

- [x] Load and validate JSON flashcard decks, with helpful errors and no
  application traceback for expected input failures
- [x] Select cards sequentially or randomly, or prioritize cards missed in
  previous sessions with adaptive mode, repeating a miss until it is answered
  correctly
- [x] Compare answers without regard to case or whitespace
- [x] Show green correct feedback and red incorrect feedback in an interactive
  terminal; display the correct answer on a separate line after a miss
- [x] Show total questions, accuracy percentage, and missed terms at the end
- [x] Accept `--stats` and `--no-stats`; show statistics by default
- [x] Let the learner type `exit` or press Ctrl+C to stop gracefully
- [x] Remove duplicate cards after case-folding and whitespace normalization
- [x] Persist adaptive history locally and save updates with atomic replacement
- [x] Check path containment, file size, and card-count limits when loading
  user-selected decks
- [x] Expand pytest coverage for CLI behavior, persistence, Unicode input, UI
  output, duplicate questions, and required acceptance cases; the current run
  reports 101 passed and 98% line coverage

## AI Collaboration Experience

### AI Tools Used

- [x] ChatGPT

### Collaboration Workflow

I described the expected behavior and constraints in prompts, reviewed the
generated code, and tried the application or ran its tests. When I found a
problem, I gave the AI a concrete example and asked for a targeted change. For
the testing work, I listed specific missing scenarios, expected results, test
style requirements, and commands to run. I asked that failing tests remain
visible instead of changing their expectations to fit the current code.

### Most Valuable AI Interactions

#### Example: Finding Behavioral Gaps in the Test Suite

**Context:** The existing suite reported high line coverage, but I suspected
that several important user flows and edge cases were not represented. I
identified adaptive history across sessions, CLI error handling, duplicate
questions, answer normalization, UI output, and persistence failures as areas
to check.

**AI Prompt:** I provided a detailed list of test cases, including what each
case should assert. I also required edits to stay inside `tests/`, reuse
fixtures and fakes, use temporary history files, type annotate the tests, and
run pytest with coverage, Black, flake8, and mypy.

**AI Response:** The AI expanded unit and integration coverage and added tests
for deck IDs, multi-session adaptive behavior, CLI subprocesses, and duplicate
cards. The new cases caught behaviors not covered by the earlier suite. In a
follow-up, I asked the AI to fix every failing test while preserving the
expected behavior.

**Your Changes:** I reviewed the test results and kept the failing assertions
as evidence instead of weakening them. Once the gaps were documented, I asked
for implementation fixes and reran the suite and quality checks.

**Outcome:** The first expanded run reported 77 passed and 15 failed at 98%
coverage. The failures showed that duplicate questions were presented, path
aliases produced different deck IDs, non-adaptive modes could be blocked by
corrupt history, and the engine did not preserve or clear missed-card history
as expected. After fixes, pytest reports 101 passed and 98% coverage; Black,
flake8, and mypy pass. The architecture test list was also updated to match
the actual suite.

### Challenges with AI Collaboration

The earlier implementation and test suite could reach high line coverage
without checking every important behavior. The AI needed a detailed list of
scenarios and expected results to add meaningful coverage. Some added tests
then failed against the existing implementation. I kept those failures as
findings, asked for fixes, and verified that all 101 tests pass afterward.

## Software Engineering Practices

### Code Quality Measures

- [x] Code formatting with Black at the project's 79-character line length
- [x] Linting with flake8
- [x] Type hints checked with mypy
- [x] Error handling and regression tests for invalid input and persistence

### Testing Strategy

The suite includes unit tests for answer checking, JSON loading, history
storage, strategies, statistics, and console output. Integration tests cover
the quiz engine and invoke the CLI in subprocesses with input piped through
stdin. Tests use temporary directories and injected fake UI/history objects so
they do not depend on a real terminal or modify the user's history file.

I added cases for `ß` matching `ss`, tabs and newlines in answers, history
write cleanup, invalid UTF-8 deck files, and correct/incorrect color output.
I also added duplicate-deck tests that assert the intended session behavior.
For example, the CLI integration test checks that a deck with two identical
cards reports one question:

```python
assert summary_line.split("|")[2].strip() == "1"
```

That assertion caught a case where the loader returned both copies. I fixed
the loader to keep the first card after case-folding and normalizing
whitespace, and to reject conflicting answers for the same normalized front.
Other fixes made deck IDs consistent for supported path aliases, limited
history reads to adaptive mode, and updated missed-card history at the end of
a session. I also added graceful `exit` handling and a working `--stats` /
`--no-stats` option. The required test names now live in
`test_flashcard_loader.py`, `test_quiz_modes.py`, and `test_integration.py`.
The final pytest run reports 101 passed, 98% application-module coverage, and
99% total coverage with `--cov=.`. I did not use strict test-driven
development throughout the project, but this round
used explicit expected outcomes to make missing behavior reviewable and
verify the fixes.

The checked-in [coverage report](coverage_report.md) records the command,
overall result, and module-by-module application coverage. The HTML report is
generated in `htmlcov/` when the command is run; Git ignores that generated
directory.
