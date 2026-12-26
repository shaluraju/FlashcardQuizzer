# AI Edit Log

**Instructions:** Use this document to track all your interactions with AI assistants during the project. This log will help you reflect on your AI collaboration process and demonstrate your learning journey.

## How to Use This Log

For each AI interaction, create a new entry with the following structure:

### Entry Template
```
## [Date] - [Brief Description]

**Context:** What were you trying to accomplish?
**AI Tool Used:** Claude/ChatGPT/Copilot/etc.
**Prompt/Request:** What exactly did you ask the AI?
**AI Response:** Summary of what the AI generated (don't copy entire code blocks)
**Changes Made:** What modifications did you make to the AI's suggestions?
**Reasoning:** Why did you make those changes?
**Outcome:** What was the final result?
**Lessons Learned:** What did you learn from this interaction?
```


## Log Entries

### 1 - 2026-12-25 - FlashcardQuizzer Architecture and Risk Design

**Context:** I was planning a modular Python CLI flashcard quiz application
with JSON decks, Sequential, Random, and Adaptive modes, a terminal interface,
cross-session missed-card history, and a pytest coverage target.

**AI Tool Used:** ChatGPT (Codex)
 
**Prompt/Request:** I used three prompts:
- `Prompt1.xml`: Design a SOLID, extensible architecture for a CLI quiz app
  with JSON loading, three quiz modes, immediate case-insensitive feedback,
  session statistics, an 80% pytest coverage target, and a future Spaced
  Repetition mode.
- `Prompt2.xml`: Specify a complete project and test layout, typed ABC
  contracts for `SelectionStrategy` and the data loader, custom exceptions,
  adaptive history persistence, and test seams for console I/O and randomness.
- `Prompt3.xml`: Identify the three main implementation risks across security,
  reliability, and ethics, with impacts and mitigations.

**AI Response:** The AI proposed separate loader, engine, strategy, UI, stats,
and history modules; ABC contracts for loading decks and selecting cards;
custom errors; and a test plan using temporary files, fake UI/history stores,
and seeded randomness. It also identified unsafe deck/output handling,
incorrect results or corrupted history, and exposure or inaccessibility of
stored study data as key risks.

**Changes Made:** I added `docs/architecture.md` with the module tree,
responsibilities, interface contracts, testing guidance, and architecture
diagrams. I added `utils/models.py`, `utils/errors.py`,
`utils/data_loader.py`, and `utils/selection_strategy.py` with typed value
objects, custom exceptions, and ABC interfaces. I documented support for both
the starter decks' lowercase keys and the requested `Front`/`Back` keys, and
replaced the unsupported Mermaid sequence diagram with a flowchart. The
architecture/interface files were pushed in commit `0f4ecd1`.

**Reasoning:** Keeping the engine behind small strategy, loader, and UI
contracts separates concerns and makes each part easier to test. Stable card
IDs and persisted missed-card IDs support adaptive mode, while validating JSON
and escaping terminal control characters reduce reliability and display risks.
Injected UI functions and a seeded `random.Random` make tests deterministic.

**Outcome:** The architecture and interface skeleton are in the repository,
and the documented diagrams use supported Mermaid flowchart/class formats. The
test suite layout and coverage plan are documented, but the application
behavior and pytest files have not yet been implemented; no tests were run for
this architecture-only work.

**Lessons Learned:** 
- AI covered the happy path well but introduced security risks (Addressed in next steps)
- I should have added more details to the prompts, AI missed to color code the results
- Each requirement in the prompt should map to a test

---

### 2 - 2026-12-26 - Harden JSON Deck Loading

**Context:** I reviewed `JSONFlashcardDataLoader` and identified risks in
unrestricted file paths, unbounded input size and card count, and card IDs that
changed when a deck was reordered.

**AI Tool Used:** ChatGPT (Codex)

**Prompt/Request:** I asked for four fixes: constrain deck paths to the
application's `data/` directory and reject absolute or escaping paths; cap
JSON files at 10 MB; cap decks at 10,000 cards; and derive stable card IDs from
card content instead of source position.

**AI Response:** The AI added path resolution and containment checks, file-size
and card-count limits, and content-hash IDs. It preserved the existing CLI
examples that pass paths beginning with `data/` and added occurrence suffixes
so identical duplicate cards still receive distinct IDs.

**Changes Made:** Updated `utils/data_loader.py` with `DECK_BASE_DIR`,
`MAX_DECK_FILE_SIZE_MB`, and `MAX_CARDS_PER_DECK`. The loader now rejects
absolute paths and paths resolving outside `data/`, checks file size before
reading, validates the maximum card count, and hashes normalized front/back
content for card IDs. Updated `docs/architecture.md` to describe these limits
and the content-based IDs.

**Reasoning:** Resolving paths before checking containment also catches
symlinks and `..` paths that escape the deck directory. Resource limits prevent
oversized inputs from consuming excessive memory or time. Content-based IDs
preserve adaptive history when cards are reordered; duplicate suffixes avoid
collisions for identical cards.

**Outcome:** The loader and architecture notes now include the requested
protections. `git diff --check` passed. 

**Lessons Learned:** 
- The security requirements must be specified clearly.
- Validating the resolved path before opening a user-selected
file, and checking resource limits before parsing is needed. 
- Stable identifiers need to survive reordering while still accounting for duplicate content.
- Regression tests for path escapes, boundary sizes, card-count limits, and reordered decks
should be added in the testing phase.

---

### 3 - 2026-12-26 - Make Answer Spacing Flexible and distinguishable

**Context:** While trying the quiz, I entered `hyper text transfer protocol`
for `Hypertext Transfer Protocol`. The current comparison ignored letter case
but still treated the added space inside “Hypertext” as a mismatch. And, I wanted 
correct/incorrect feedback to be easier to distinguish. 

**AI Tool Used:** ChatGPT (Codex)

**Prompt/Request:** I asked to ignore case and whitespace differences in
answers, show correct feedback in green and incorrect feedback in red, and put
the expected answer on a new line after an incorrect response.

**AI Response:** The AI normalized answers by case-folding and removing
whitespace, then updated the console UI to use ANSI colors in interactive
terminals and print the correction on its own line.

**Changes Made:** Updated `utils/answer_checker.py` so answer comparison
ignores case and all whitespace. Updated `utils/ui.py` with TTY-aware ANSI
color support and an injectable `use_color` setting. The `Correct!` feedback
is green; the `Incorrect.` label is red; and `Correct answer: ...` is printed
on the following line. Updated the behavior and UI testing notes in
`docs/architecture.md`.

**Reasoning:** Removing whitespace accepts the observed answer while retaining
case-insensitive matching. TTY-aware color provides visual feedback in normal
interactive use without adding escape sequences to redirected output, and the
separate correction line is easier to read.

**Outcome:** `hyper text transfer protocol` matches `Hypertext Transfer
Protocol`. Correct and incorrect feedback use green and red in an interactive
terminal, and a wrong answer is followed by the expected answer on its own
line. Tests have not yet been added or run; these answer-checking and UI cases
remain for the pytest phase.

**Lessons Learned:** 
- I need to specify the normalization rules explicit because ignoring all
whitespace also makes `New York` equivalent to `NewYork`. 
- I need to specify the requirements clearly.

---

### 4 - 2026-12-26 - Expand Pytest Coverage and Identify Behavioral Gaps

**Context:** After the initial test suite was in place, I noticed that passing
tests and line coverage did not prove that the application's important user
flows and edge cases were covered. I wanted to check the CLI, adaptive history
across sessions, duplicate questions, Unicode answer matching, UI output, and
failure handling.

**AI Tool Used:** ChatGPT (Codex)

**Prompt/Request:** I identified the testing gaps and supplied a detailed
prompt with specific tests for deck IDs, quiz-engine persistence and
interruptions, adaptive sessions, CLI exit codes and output, component edge
cases, and duplicate questions. I also specified the project constraints:
tests only, reuse fixtures and fakes, use temporary history files and
subprocesses where appropriate, annotate tests, follow Arrange/Act/Assert,
and run pytest coverage, Black, Flake8, and Mypy. I explicitly asked that
failing tests expose incorrect behavior instead of being weakened to match the
implementation.

**AI Response:** The AI added focused unit and integration tests, including
new suites for deck ID behavior, adaptive sessions, and duplicate questions.
The tests exercise full CLI runs, persisted history, seeded random selection,
Unicode and whitespace normalization, and terminal feedback. The suite also
exposed cases where current production behavior does not meet the requested
expectations.

**Changes Made:** Added tests under `tests/unit/` and `tests/integration/`,
extended the existing fixtures and component tests, and updated a loader test
so it checks distinct IDs for distinct cards rather than expecting duplicate
cards to remain. No production modules were changed. The pytest run reported
77 passed and 15 failed with 98% coverage. The failures include duplicate
cards not being removed, deck ID aliases producing different IDs, corrupt
history blocking sequential and random modes, failed history saves hiding the
summary, interrupted quizzes not saving completed misses, and later correct
answers not clearing prior misses. Black, Flake8, and Mypy all passed.

**Reasoning:** I provided concrete scenarios and expected outcomes so the
tests would check behavior rather than merely execute lines. Keeping the
failing tests makes the remaining gaps visible for the implementation step.
The request said to modify only files under `tests/`, so `docs/architecture.md`
was not updated in this interaction even though the prompt also mentioned it.

**Outcome:** The test suite now covers more of the expected application
behavior. The first run confirmed 98% line coverage but had 15 behavioral
failures. After a follow-up implementation pass, the suite reports 93 passed
and 98% coverage; Black, flake8, and mypy pass.

**Lessons Learned:**
- I learned that line coverage alone can miss important behavioral gaps. The
  app had high coverage, but duplicate questions and several cross-session
  history cases still lacked checks.
- I guided the AI by identifying the missing scenarios and stating the
  expected outcomes, constraints, and validation commands. This made the test
  work more specific and reviewable.
- Some behavior produced by earlier AI implementation work did not match the
  intended requirements: duplicate cards were still asked, history handling
  affected non-adaptive modes, and misses were not updated or preserved in
  later-session and interruption cases. Tests helped reveal these issues.

**Follow-up Implementation:** I asked the AI to fix the failing tests without
changing their expected behavior. The loader now removes equivalent duplicate
cards, rejects conflicting answers for the same normalized front, and creates
IDs from normalized content. Deck IDs normalize the supported `data/` path
alias. The engine loads old misses only for adaptive selection, updates
per-deck misses after a session, displays the summary before reporting a save
error, and preserves completed misses on interruption. I also updated
`docs/architecture.md` to list the real test files and current behavior. The
final pytest run reports 93 passed at 98% coverage.

---

### 5 - 2026-12-26 - Complete the Assignment Acceptance Requirements

**Context:** I compared the assignment checklist with the implementation and
found requirements that were still missing: a `--stats` option, a graceful
`exit` command, adaptive retries for incorrect questions, and the specific
acceptance test filenames and names. The assignment also required five
documented AI interactions and an up-to-date README.

**AI Tool Used:** ChatGPT (Codex)

**Prompt/Request:** I supplied the assignment instructions and a checklist of
the gaps I found. I specifically called out that adaptive mode only
prioritized previous-session misses and that the engine's repeat guard
prevented a missed question from being retried in the current session.

**AI Response:** The AI added the `QuizMode` abstract base class while
preserving `SelectionStrategy` as a compatibility alias, made adaptive mode
repeat a miss until it is answered correctly, added `exit` and stats CLI
options, and created the required named acceptance tests. The suite also
checks a complete three-question session and its calculated summary.

**Changes Made:** Updated the strategy contract and quiz history to track
correctly answered cards. The engine now permits repeats only for strategies
that declare repeat support, stops cleanly when the user types `exit`, and
preserves the summary and history behavior. Added `--stats` and `--no-stats`
with summary output enabled by default. Added `test_flashcard_loader.py`,
`test_quiz_modes.py`, and `test_integration.py`, and refreshed the README,
architecture notes, project report, and checked-in coverage summary.

**Reasoning:** The retry state is explicit: adaptive selection keeps a missed
card eligible until it is answered correctly. Sequential and random modes
remain one-pass. This lets the adaptive strategy meet the retry requirement
without removing the engine's repeat protection for other strategies.

**Outcome:** The named acceptance cases pass, including a test that verifies
the first missed question is asked again. Running
`python -m pytest tests/ --cov=. --cov-report=html --cov-report=term` reports
101 passing tests, 99% total coverage, and writes the HTML report to
`htmlcov/`. Application modules have 98% coverage. Black, Flake8, and Mypy
pass.

**Lessons Learned:**
- I found that the earlier adaptive behavior met the cross-session
  prioritization goal but did not meet the assignment's current-session retry
  requirement. The distinction needed an explicit test and state for cards
  answered correctly.
- Naming and organization can be part of an acceptance checklist. Equivalent
  tests under different names did not satisfy the requested file and test
  names, so I added the specified acceptance suites.
- A clear stop command needs handling in the quiz loop, and it should still
  return the partial summary without treating `exit` as an incorrect answer.

## Tips for Effective AI Collaboration

### 1. Be Specific in Your Requests
- ❌ "Write a function"
- ✅ "Write a function that validates email addresses using regex, returns a boolean, and includes proper error handling"

### 2. Provide Context
- Include relevant code snippets
- Explain the larger goal
- Mention any constraints or requirements

### 3. Review and Understand
- Never copy AI code without understanding it
- Ask for explanations of complex logic
- Test the code before accepting it

### 4. Iterate and Refine
- Use follow-up questions to improve the code
- Ask for alternative implementations
- Request code reviews and suggestions

### 5. Document Your Process
- Keep detailed notes in this log
- Explain your decision-making process
- Track what works and what doesn't

## Common AI Collaboration Patterns

### Code Generation
- Initial implementation of classes/functions
- Boilerplate code creation
- Test case generation

### Code Review
- Ask AI to review your code for issues
- Request suggestions for improvements
- Get feedback on code structure

### Problem Solving
- Debugging help
- Algorithm suggestions
- Architecture advice

### Learning and Explanation
- Ask for explanations of complex concepts
- Request examples of design patterns
- Get guidance on best practices

## Reflection Questions

As you work through the project, consider these questions:

1. **What types of tasks did AI help with most effectively?**
2. **Where did you need to make the most modifications to AI suggestions?**
3. **What patterns did you notice in AI strengths and weaknesses?**
4. **How did your prompting technique improve over time?**
5. **What would you do differently in future AI collaborations?**

## Summary Statistics

At the end of your project, fill out these statistics:

- **Total AI interactions:** ___
- **Lines of AI-generated code used:** ___
- **Lines of AI-generated code modified:** ___
- **Most helpful AI interaction:** ___
- **Most challenging AI interaction:** ___
- **Biggest lesson learned:** ___

---

**Note:** This log is a required component of your final project report. Be thorough and honest in your documentation to demonstrate your learning process and AI collaboration skills.
