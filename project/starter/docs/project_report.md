# AI-Assisted Development Project Report

**Student Name:** Shalemuraju Katari

**Project Title:** FlashcardQuizzer

**Date:** 2026-Dec-26

## Executive Summary

FlashcardQuizzer is a small Python command-line app for studying flashcards
stored in JSON files. You pick a deck and a mode (sequential, random, or
adaptive), answer each card in the terminal, and get green or red feedback
straight away. At the end you see how many questions you answered, your
accuracy, and which terms you missed. Adaptive mode keeps asking a missed card
until you get it right, and it saves your misses so the next session starts
with them.

AI wrote most of the code, but I didn't accept it as-is. It planned the
modules and produced a first version. After that, most of my time went into
reviewing its output, and **that review is where the real problems came
out.** I found security holes in the deck loader, an answer checker that
rejected an extra space, a test suite with 98% coverage that missed whole
features, and several assignment requirements the AI had simply left out. I
also rejected AI suggestions that would have hidden bugs. The final suite has
101 passing tests at 99% coverage, and Black, flake8 and mypy all pass.

## Project Overview

### Problem Statement

I wanted a quick way to drill terms from a file without signing up for a study
website or opening a GUI app. A list of cards in a text file is easy to write,
but it won't quiz you, it won't remember what you got wrong, and it shows the
cards in the same order every time.

### Solution Approach

The app targets Python 3.10+ and only needs the standard library to run. A
deck can be a JSON array of cards or an object with a `cards` array, and cards
can use either `front`/`back` or `Front`/`Back`. The loader validates every
card, caps files at 10 MB and decks at 10,000 cards, and refuses any path that
points outside the `data/` folder.

Each job gets its own module: loading, models, answer checking, card
selection, history, the quiz engine, stats, and terminal I/O. The engine only
talks to the UI and history through small interfaces, so the tests can pass in
fakes instead of a real terminal or a real history file.

### Final Features

- [x] Load and validate JSON decks in both formats, with friendly error
  messages instead of tracebacks
- [x] Sequential, random and adaptive modes; adaptive re-asks misses until
  they're answered correctly and remembers them between sessions
- [x] Answer matching that ignores case and whitespace
- [x] Green/red feedback, with the correct answer shown after a miss
- [x] End-of-quiz summary table, on by default, with `--stats`/`--no-stats`
- [x] Quit any time by typing `exit` or pressing Ctrl+C
- [x] Duplicate cards are removed, and conflicting answers for the same
  question are rejected
- [x] History is saved atomically so a crash can't leave a half-written file
- [x] Path, file size and card count checks on user-selected decks

## AI Collaboration Experience

### AI Tools Used

- [x] ChatGPT (Codex), for generating and changing the code
- [x] Claude (Claude Code), for turning my review notes into the structured
  XML prompts I gave to Codex

### Collaboration Workflow

My loop was: Codex generates, I review, and I write up what I found. Then
Claude helps me turn those notes into a structured XML prompt (task, context,
requirements, constraints), and Codex makes the fix. For bigger changes I
listed exact file names and the expected result for each case.

The review was my job. I went through each change with the course's code
review checklist, compared it with the assignment instructions, played the
app with real decks and odd inputs, and ran pytest, flake8 and mypy. When
something was wrong, I didn't ask for a rewrite. I pointed at the specific
input that broke and asked for a targeted fix.

**What my reviews found:**
- **Bugs:** the loader opened any path and read files of any size; card IDs
  changed when a deck was reordered; an extra space made a correct answer
  wrong.
- **Test gaps:** nothing tested multi-session history, real CLI runs, Ctrl+C,
  corrupt history or duplicate cards. Once I specified those tests, 15 of
  them failed and exposed real bugs.
- **Missing requirements:** colored feedback, `--stats`, quitting with
  `exit`, adaptive mode re-asking misses, the required test names, and a rule
  I added myself: no duplicate questions when decks overlap.
- **Rejected suggestions:** a test prompt that hid known bugs behind `xfail`
  markers, a Mermaid diagram that didn't render, and a first prompt draft
  that was too long to be useful.

### Most Valuable AI Interactions

#### Example 1: Hardening the Deck Loader

**Context:** The first loader would open any path you gave it and read the
whole file into memory.

**AI Prompt:** I reviewed the loader and found the problems myself, then
turned them into a fix prompt with four items: keep paths inside `data/`, cap files at 10
MB, cap decks at 10,000 cards, and base card IDs on content instead of
position.

**AI Response:** Codex added a containment check, both limits and hashed IDs.

**Your Changes:** I made sure the check runs after resolving the path, so
`..` and symlinks can't get around it, and that `data/x.json` still works.

**Outcome:** Paths like `../../etc/passwd` and oversized decks now fail with a
clear error.

#### Example 2: Tests That Check Behavior, Not Lines

**Context:** The suite was at 98% coverage with 58 tests, but I didn't trust
it. I checked each feature against the tests and found whole areas with no
real checks, such as multi-session history, Ctrl+C and real CLI runs. I also
asked myself what happens if two decks overlap and the same question appears
twice. Nothing tested that either.

**AI Prompt:** I gave a long prompt that listed every scenario and what it
should assert. It said to only touch `tests/`, and it said that if a test
fails, the AI should report it rather than change the test to pass.

**AI Response:** Codex added deck ID, multi-session, CLI subprocess and
duplicate-question tests.

**Your Changes:** I rejected a draft that marked known bugs as `xfail`. I
checked each failure to confirm it was a real bug, then kept the failing
tests exactly as written and used them as a bug list for the next prompt.

**Outcome:** 15 of the 92 tests failed on the first run. That turned up
duplicate questions, split history, corrupt history breaking modes that don't
use it, and misses lost on Ctrl+C. All of them are fixed now.

### Challenges with AI Collaboration

The AI was good at code that looked finished. It wrote clean modules with
docstrings and type hints, but it would leave out parts of the spec I hadn't
spelled out. My first adaptive mode moved earlier misses to the front, but it
never re-asked a card inside the same session, which is what the assignment
wanted. The engine even had a guard that blocked repeats. The AI didn't flag
that conflict. I found it by reading the spec line by line against the code.

## Software Engineering Practices

### Code Quality Measures

- [x] Black formatting at 79 characters
- [x] flake8 and mypy, both clean
- [x] Type hints on every function
- [x] Docstrings on modules, classes and public methods
- [x] Custom exceptions caught in `main.py`, printed as one-line errors

### Testing Strategy

Every module has unit tests, and the engine and CLI have integration tests.
The CLI tests run `main.py` in a subprocess with piped input, so they check
what a user would actually see. Tests use `tmp_path` and fakes, so they never
touch the real history file.

Coverage is 99% with `--cov=.` (98% for the app modules alone). I didn't do
strict TDD for the whole project, but the second half was close to it: I wrote
expected outcomes first and only then asked for code changes. One example is
this check that two identical cards show up as one question:

```python
assert summary_line.split("|")[2].strip() == "1"
```

It failed at first because the loader kept both copies.

### Design Patterns Used

- **Strategy Pattern:** `QuizMode` in `utils/selection_strategy.py` is an
  abstract class with one job, picking the next card. `SequentialStrategy`,
  `RandomStrategy` and `AdaptiveStrategy` each implement it. I chose this
  because the three modes really are three algorithms for the same decision.
  The engine doesn't care which one it has. It keeps calling
  `select_next_card()` until it gets `None`. Adding a spaced repetition mode
  later would mean writing one new class without touching the engine. The
  pattern also made adaptive mode easy to test in isolation.
- **Factory Pattern:** `StrategyFactory` in `utils/strategy_factory.py` turns
  the `-m` string into a strategy object, and `main.py` hands that object to
  `QuizEngine`. I wanted the mode name parsing in one place so the engine
  never sees raw user input. The factory also takes an optional seeded
  `Random`, which is how the tests get a predictable shuffle.

I also considered Observer and Singleton from the guide. Neither fit: there's
only one listener, and a singleton store would make testing harder.

### Code Structure and Organization

`main.py` only parses arguments, wires the pieces together and turns errors
into exit codes. Everything else lives in `utils/`, one concern per module,
and nothing outside `ui.py` prints anything.

The biggest refactor was adding `correctly_answered_card_ids` to the session
history. That let adaptive mode repeat cards without removing the repeat
guard that protects the other modes.

## Technical Challenges and Solutions

### Challenge 1: Adaptive Mode That Actually Repeats

**Problem:** Adaptive mode needed to re-ask missed cards in the same session,
but the engine treated a repeated card as a bug.

**Solution:** Strategies now declare `allows_repeats`. Only adaptive says
yes, and it keeps a missed card in play until it's answered correctly.

**AI Involvement:** Codex wrote the change once I explained the conflict. It
didn't spot the conflict by itself.

**Lessons Learned:** If a requirement is subtle, write the test first.
`test_adaptive_mode_behavior` made the gap obvious.

### Challenge 2: Answers With Extra Spaces

**Problem:** `hyper text transfer protocol` was marked wrong for "Hypertext
Transfer Protocol".

**Solution:** The checker case-folds and removes all whitespace before
comparing.

**AI Involvement:** The AI made the change in one pass.

**Lessons Learned:** That fix means `New York` and `NewYork` now match. I
decided that was acceptable for flashcards, but I should have stated the rule
myself instead of letting the AI choose it.

## Code Quality Analysis

### Metrics

- Lines of code: about 770 in the app and 1,250 in tests (not counting blank
  lines or comments)
- Test coverage: 99% (101 tests)
- Number of functions/classes: 42 functions, 23 classes
- Linting score: 0 flake8 warnings, 0 mypy errors, Black clean

### Self-Assessment

- **Code Readability:** 4. The modules are small and the names are clear, but
  the engine loop is still fairly dense.
- **Code Maintainability:** 4. A new mode is one class plus one line in the
  factory. The history merge rules are tricky, though.
- **Test Quality:** 5. The tests check behavior from the user's side, not
  just lines, and they caught real bugs.
- **Documentation:** 4. The README, architecture notes and log are current,
  but some parts of the log read more like a changelog than a story.

## Learning Outcomes

### Technical Skills Developed

I got comfortable with abstract base classes, `argparse.BooleanOptionalAction`,
atomic writes (temp file, then `Path.replace`), and testing a CLI through
subprocesses. I also learned that `casefold()` makes `ß` match `ss`, while
`lower()` doesn't.

### AI Collaboration Skills

Structured prompts made a big difference. Once I listed files, constraints
and expected results, the output needed far fewer fixes. Telling the AI not
to weaken failing tests was the most useful single line I wrote. I also
learned that generating code is the easy part. Every real problem in this
project came out of my own review, not from the AI that wrote the code.

### Software Engineering Insights

Coverage is a floor, not a goal. 98% coverage was hiding several real bugs.
Patterns are worth it when there's a real variation point. Here the quiz mode
was the one place that clearly needed it.

## Reflection

### What Worked Well

Trying odd inputs by hand found bugs faster than reading code, and failing
tests made a good to-do list. I'm most proud of the test suite, because it
describes what the app is supposed to do.

### What Could Be Improved

I'd compare the spec against my plan before generating any code. Several
gaps (`exit`, `--stats`, the exact test names) were in the instructions from
day one, and I only caught them at the end. I'd also save every prompt to a
file as I go, since some of mine weren't kept.

### Future Enhancements

- A real spaced repetition mode with review intervals
- Loading several decks at once, with duplicates removed across them
- Partial credit for near-miss answers
- Keeping older misses when a session ends early, instead of replacing them

## Conclusion

I started out thinking of AI as something that writes code for me. I now see
it more as a fast junior developer. It's very productive, but it needs clear
specs, and I have to review everything it hands back. I'll keep writing
structured prompts, testing behavior instead of chasing coverage, and
checking the spec before calling anything done.

## Appendices

### Appendix A: AI Interaction Log

See [ai_edit_log.md](ai_edit_log.md). The key entries are #2 (loader
security), #4 (behavior tests that exposed 15 bugs) and #5 (adaptive repeats
and the acceptance requirements).

### Appendix B: Code Statistics

`python -m pytest --cov=. --cov-report=html` reports 101 passed and 99% total
coverage. The per-module numbers are in
[coverage_report.md](coverage_report.md). The HTML report is written to
`htmlcov/`, which Git ignores.

### Appendix C: Additional Resources

- The course's code review checklist, prompting guide and patterns guide
- Python docs for `argparse`, `abc` and `pathlib`
