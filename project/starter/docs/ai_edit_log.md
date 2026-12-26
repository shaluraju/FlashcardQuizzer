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
