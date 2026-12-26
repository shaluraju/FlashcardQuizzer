# AI Edit Log

This is my record of how I worked with AI on FlashcardQuizzer: what I asked,
what came back, and what I kept, changed or threw out. ChatGPT (Codex) wrote
and edited the code. I used Claude (Claude Code) to help turn my review notes
into structured XML prompts.

I reviewed everything the AI produced before keeping it. For each change I
read the code against the course's code review checklist and the assignment
instructions, ran the app with real decks, and ran pytest, flake8 and mypy.
That review is where the bugs, test gaps and missing requirements in this log
came from.

## What My Reviews Found

| Type | What I found | Entry |
|---|---|---|
| Security bug | The loader opened any path (`../../etc/passwd`) and read files of any size | 2 |
| Reliability bug | Card IDs came from position, so reordering a deck broke adaptive history | 2 |
| Bug | `hyper text transfer protocol` was marked wrong for "Hypertext Transfer Protocol" | 3 |
| Missing requirement | No colored feedback for correct and incorrect answers | 3 |
| Test gap | 98% coverage, but no tests for multi-session history, real CLI runs, Ctrl+C or duplicate cards | 4 |
| Requirement I added | Overlapping decks must never ask the same question twice | 4 |
| Rejected AI suggestion | A test prompt that hid known bugs behind `xfail` markers | 4 |
| Bugs (from my tests) | 15 failing tests: duplicates, split history, corrupt history breaking other modes, lost misses and more | 4 |
| Missing requirements | No `--stats`, no `exit` command, adaptive mode never re-asked misses, required test names absent | 5 |

Where I still had the original prompt, I quote part of it. A few early prompts
weren't saved, and for those I've described what I asked instead of
pretending to quote it.

## Log Entries

### 1 - 2026-12-25 - Planning the Architecture and the Risks

**Context:** Before writing any code, I wanted a plan for a modular CLI quiz
app. It needed JSON decks, three quiz modes, a terminal UI, missed cards saved
between sessions, and at least 80% test coverage.

**AI Tool Used:** ChatGPT (Codex)

**Prompt/Request:** I used three XML prompts, one after another. The first
asked for a SOLID architecture that could take a spaced repetition mode later.
The second asked for the file layout, typed ABC contracts, custom exceptions
and test seams. The third asked for the top risks:

```xml
<task>
Identify top 3 risks for this FlashcardQuizzer implementation and mitigation
strategies
</task>
<risk_categories>
- Security risks (file handling, path traversal, data validation, ...)
- Reliability risks (error handling, JSON parsing edge cases, adaptive
  history corruption, RNG in Random mode, Unicode in flashcards)
- Ethical risks (data privacy, user data persistence for adaptive mode,
  accessibility)
</risk_categories>
<format>
For each of top 3 risks: What could go wrong / Impact / How we'll prevent it
</format>
```

**AI Response:** It proposed separate loader, engine, strategy, UI, stats and
history modules behind small interfaces. The test plan used temp files, fake
UI and history objects, and a seeded random generator. For risks, it named
unsafe file handling, corrupted history, and exposure of saved study data.

**Changes Made:** I kept the module split and the interfaces and wrote them up
in `docs/architecture.md`. I added `models.py`, `errors.py`, `data_loader.py`
and `selection_strategy.py` as typed skeletons. Two things I changed myself:
- The AI only planned for the spec's `Front`/`Back` keys, but the starter
  decks use lowercase `front`/`back`. I made the loader accept both.
- It drew a Mermaid sequence diagram that didn't render on GitHub. I
  replaced it with a flowchart.

This went in as commit `0f4ecd1`.

**Reasoning:** Small interfaces mean I can test the engine without a real
terminal or file. The risk list told me what to harden first.

**Outcome:** The skeleton and docs were in place. No behavior or tests yet.

**Lessons Learned:**
- The plan handled the happy path well, but the security points stayed
  abstract until I asked for concrete fixes (entry 2).
- My prompts didn't mention colored output, so the plan left it out. If it's
  not in the prompt, don't expect it.
- Every requirement in a prompt should map to a test.

---

### 2 - 2026-12-26 - Hardening the Deck Loader

**Context:** I reviewed the generated `JSONFlashcardDataLoader` using the
risk list from entry 1, and found three problems:
- **Path traversal:** any path could be opened, including `../../etc/passwd`.
- **No size limits:** a huge file would be read straight into memory.
- **Unstable IDs:** card IDs were based on position, so reordering a deck
  would scramble adaptive history.

**AI Tool Used:** Claude to turn my findings into a prompt, then ChatGPT
(Codex) to make the change

**Prompt/Request:** Claude's first draft was a long, detailed XML prompt. I
asked for a simpler one with a short code example for each fix. This is part
of what I sent to Codex:

```xml
<task>Fix three security/reliability risks in JSONFlashcardDataLoader</task>
<fix>
  <name>Path Traversal Protection</name>
  <problem>User can load any file using ../../etc/passwd</problem>
  <solution>
  - Define DECK_BASE_DIR = Path(__file__).parent.parent / "data"
  - Reject absolute paths
  - Use path.is_relative_to(DECK_BASE_DIR) check
  </solution>
</fix>
<fix>
  <name>File Size Limit</name>
  <problem>No max file size, 10GB file causes OOM crash</problem>
  <solution>- Define MAX_DECK_FILE_SIZE_MB = 10 ...</solution>
</fix>
```

It also asked for a 10,000-card limit and for IDs based on card content.

**AI Response:** Codex resolved the path before checking it, added both
limits, and hashed the normalized front and back to make IDs. It also added
a counter suffix so two identical cards wouldn't share an ID.

**Changes Made:** I reviewed the new loader line by line against the
prompt. I made sure
the containment check runs on the *resolved* path, because otherwise a
symlink could still escape. I also kept `data/glossary.json` working, since
the README examples use that form. `docs/architecture.md` now documents the
limits.

**Reasoning:** Checking the path before resolving it would have looked
correct but been bypassable. Hashed IDs mean history survives reordering.

**Outcome:** Bad paths and oversized decks now fail with a friendly error.
`git diff --check` passed. Tests for these cases came later, in entry 4.

**Lessons Learned:**
- Security requirements have to be spelled out. The AI won't add them on
  its own.
- A short, specific prompt with a code example worked better than the long
  version.
- Content-based IDs still need a plan for duplicate cards.

---

### 3 - 2026-12-26 - Flexible Answer Spacing and Colored Feedback

**Context:** While playing a quiz I typed `hyper text transfer protocol` for
"Hypertext Transfer Protocol" and was marked wrong. Case was already ignored,
but the extra space wasn't. The feedback was also hard to scan, because
"Correct" and "Incorrect" looked the same.

**AI Tool Used:** ChatGPT (Codex)

**Prompt/Request:** I didn't save this prompt. I asked Codex to ignore case
and whitespace differences, show correct answers in green and incorrect ones
in red, and print the expected answer on its own line after a miss. I gave
the HTTP example as the failing case.

**AI Response:** It case-folded both strings and stripped all whitespace
before comparing. It added ANSI colors that only turn on when output is a
real terminal, and it moved the correction to a new line.

**Changes Made:** I kept the change and the TTY check, because piped output
shouldn't be full of escape codes. I added an injectable `use_color` option
so tests can check the colors directly.

**Reasoning:** Stripping all whitespace fixed the case I hit. It also means
`New York` matches `NewYork`. I thought about only collapsing repeated
spaces, but that wouldn't fix `hyper text` vs `Hypertext`. I decided matching
too much was fine for a study tool.

**Outcome:** The HTTP answer is accepted. Feedback is green or red in a
terminal and plain when piped.

**Lessons Learned:**
- I let the AI pick the normalization rule. Next time I'll state the rule
  myself and list the edge cases I'm willing to accept.
- Playing the app myself found this in seconds, and no test would have.

---

### 4 - 2026-12-26 - Tests That Check Behavior, Not Just Lines

**Context:** The suite had 58 passing tests and 98% coverage, but I didn't
trust the number. I went through the features one by one and checked which
tests actually exercised them. **I found big gaps:** nothing tested adaptive
history across two sessions, real CLI runs, Ctrl+C mid-quiz, corrupt history
files, or duplicate cards.

**AI Tool Used:** Claude to turn the identified gaps into a prompt, then ChatGPT
(Codex) to write the tests

**Prompt/Request:** This one took a few rounds:
- **Rejected draft.** Claude's first draft of the prompt marked the tests
  for suspected bugs `xfail(strict=True)` so the suite would stay green. I
  rejected it: *"I don't want to discuss about bugs or need any placeholders.
  Just generate the prompt about the test coverage."* I wanted plain tests
  that fail when the behavior is wrong.
- **A requirement I added.** While reviewing the loader I checked what
  happens when two decks overlap. Nothing stopped the same card from being
  asked twice. I made it a requirement: *"Reading only a single file is okay
  but having duplicate questions is not acceptable. Update this as a test
  requirement to the prompt."*
- **Final prompt.** Part of the version I sent to Codex:

```xml
<task>Improve the pytest suite for the FlashcardQuizzer project so it covers
all functionality, not just lines. Only add or edit files under tests/.</task>
<context>
- Reuse the existing fixtures and fakes (FakeUI, FakeHistoryStore, ...).
- Do not modify main.py or utils/. If a new test fails because the behavior
  seems wrong, stop and report it instead of changing the test to match.
</context>
<test_requirements>
1. Deck ID: "data/x.json" and "x.json" give the same ID ...
2. Quiz engine: the summary is still shown when saving history fails ...
3. Adaptive mode across sessions: session 1 misses a card; session 2 in
   adaptive mode asks that card first ...
```

**AI Response:** Codex added `test_deck_id.py`, `test_adaptive_sessions.py`
and `test_no_duplicate_questions.py`, extended the CLI and engine tests, and
ran everything.

**Changes Made:** No production code changed in this step. The run gave
**77 passed, 15 failed**, still at 98% coverage. I went through each failure
to confirm it was a real bug and not a bad test, then kept all 15. The bugs
they exposed were:
- duplicate cards were asked twice
- `data/x.json` and `x.json` saved history under different IDs
- a corrupt history file broke sequential and random mode, which don't use
  history
- a failed save hid the summary
- Ctrl+C lost the misses so far
- a card answered correctly later stayed in history forever

The prompt also asked for an `architecture.md` fix, but it said "only
`tests/`" too. Codex followed the stricter rule, which I think was right.

**Follow-up:** Next I asked Codex to make the failing tests pass *without
changing what they expect*. The loader now drops duplicate cards and rejects
two different answers for the same question. Deck IDs treat `data/x.json` and
`x.json` as the same deck. The engine only reads history in adaptive mode,
shows the summary before reporting a save error, and saves misses on Ctrl+C.
Result: 93 passed at 98%.

**Reasoning:** If I'd let the AI "fix" the tests, I'd have had a green suite
and the same bugs.

**Outcome:** 15 real bugs found and fixed, and the tests stay in the suite.

**Lessons Learned:**
- 98% coverage was hiding a lot. Coverage tells you a line ran, not that it
  did the right thing.
- "Report failures, don't adjust the test" was the most valuable line in any
  prompt I wrote.
- Refusing the `xfail` placeholders was the right call. They would have kept
  the suite green while the bugs were still there.

---

### 5 - 2026-12-26 - Meeting the Remaining Acceptance Requirements

**Context:** Before submitting, I reviewed the code against the assignment
instructions line by line. **I found requirements the AI had missed:**
- no `--stats` flag
- typing `exit` was graded as a wrong answer instead of quitting
- adaptive mode never re-asked a missed card in the same session, and the
  engine actively blocked repeats
- the six required test names and files didn't exist
- the log had only four entries

**AI Tool Used:** Claude to write my gap list up as a table, ChatGPT (Codex)
for the changes

**Prompt/Request:** I gave Codex the instructions plus my gap table. The key
row was:

> **Adaptive mode repeats incorrect questions** — Not implemented. Adaptive
> mode asks each card once and only moves earlier-session misses to the
> front. It never repeats a miss within a session. The engine also rejects
> repeated cards (`StrategyError`), so this is a design change.

**AI Response:** Codex added a `QuizMode` base class and kept
`SelectionStrategy` as an alias so nothing broke. It added
`correctly_answered_card_ids` to the session history, a strategy flag
`allows_repeats` (only adaptive sets it), `exit` handling in the engine, and
`--stats`/`--no-stats`. It also created `test_flashcard_loader.py`,
`test_quiz_modes.py` and `test_integration.py` with the six required test
names.

**Changes Made:** I checked that the engine still blocks repeats for
sequential and random mode instead of the guard simply being removed. I also
played a game myself: missed a card, saw it come back, typed `exit`, and got
a summary that didn't count `exit` as a wrong answer. I updated the README,
architecture notes and coverage report to match.

**Reasoning:** Making "repeats allowed" something a strategy declares keeps
the safety check for the other modes.

**Outcome:** 101 tests pass at 99% total coverage (98% for app modules).
Black, flake8 and mypy are clean.

**Lessons Learned:**
- My earlier adaptive mode met the spec's "prioritize earlier misses" line
  but not the "repeat within a session" requirement. I should have read the
  spec against the code before calling it done.
- Exact names can be part of the grade. Equivalent tests under different
  names didn't count.
- `exit` needs handling inside the loop, or it gets marked as a wrong answer.

---

## Reflection Questions

1. **What types of tasks did AI help with most effectively?**
   Scaffolding: module skeletons, type hints, docstrings, and large batches of
   tests once I'd described the scenarios. Claude was useful for turning my
   rough review notes into clear, structured prompts.

2. **Where did you need to make the most modifications to AI suggestions?**
   Behavior around adaptive history: what to save, when, and for which
   modes. The first version had six separate bugs there (entry 4) and still
   didn't re-ask misses (entry 5).

3. **What patterns did you notice in AI strengths and weaknesses?**
   It writes code that looks finished and passes its own tests, but it fills
   gaps in the spec with its own assumptions and doesn't mention them. None
   of the bugs or missing requirements in this log were pointed out by the
   code-generating AI. I found them by reviewing, testing and playing the
   app. It
   follows explicit constraints very well, like "only touch `tests/`" or
   "don't weaken failing tests".

4. **How did your prompting technique improve over time?**
   My first prompts listed features. Later ones listed exact files, expected
   outcomes for each case, what not to touch, and what to do when something
   fails. I also learned that shorter is often better (entry 2).

5. **What would you do differently in future AI collaborations?**
   Compare the spec to my plan before generating code, write the key
   acceptance tests first, and save every prompt to a file as I go.

## Summary Statistics

- **Total AI interactions:** 5 logged here, plus a few dozen smaller
  follow-ups (reviews, re-runs, small fixes) that I didn't log individually
- **Lines of AI-generated code used:** about 770 lines of app code and about
  1,250 lines of tests (non-blank, non-comment); almost all of it was written
  by AI and reviewed by me
- **Lines of AI-generated code modified:** about 160 lines added and 75
  removed in `main.py` and `utils/` across the two fix rounds (commits
  `cf4d2a2` and `1c4d838`)
- **Most helpful AI interaction:** Entry 4, the behavior tests that found 15
  bugs hidden behind 98% coverage
- **Most challenging AI interaction:** Entry 5, making adaptive mode repeat
  misses without removing the engine's repeat guard
- **Biggest lesson learned:** Coverage isn't correctness. Tell the AI what
  the right behavior is, and don't let it change a test just to make it pass.
