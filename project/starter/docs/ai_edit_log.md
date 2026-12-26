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

---

## Example Entry

> This entry shows the expected level of detail. It does **not** count toward your five required entries. Delete it before you submit.

### 2024-01-15 - Flashcard Loader Validation

**Context:** I needed a module that loads flashcards from a JSON file and rejects bad data with a clear message instead of a traceback.

**AI Tool Used:** Claude Code

**Prompt/Request:** "Create `data_loader.py` with a function that loads flashcards from a JSON file. Support both a plain list of `{"front", "back"}` objects and a `{"cards": [...]}` wrapper. Raise a custom exception with a helpful message if the file is missing, the JSON is malformed, or a card has no `back`. Use type hints."

**AI Response:** Claude generated a `load_flashcards()` function and a `FlashcardLoadError` exception. It handled both JSON formats and a missing file, but it caught every exception with a bare `except:` and only checked for `front`.

**Changes Made:** 
- Replaced the bare `except:` with specific `FileNotFoundError` and `json.JSONDecodeError` handlers
- Added validation that every card has non-empty `front` and `back` strings
- Added the card's position to the error message so the user can find the bad entry

**Reasoning:** 
- A bare `except:` hides real bugs, including `KeyboardInterrupt`
- A card without a `back` would break the quiz loop later, far from the cause
- A message that names the bad card is far easier to act on

**Outcome:** The loader now rejects bad decks with one readable line, and `test_load_missing_required_field` passes.

**Lessons Learned:** 
- AI covered the happy path well but under-specified the error handling
- Naming the exact failure cases in the prompt produced better code than asking for "error handling"
- Each requirement in the prompt should map to a test

---

## Your Log Entries

### 2026-12-26 - FlashcardQuizzer Architecture and Risk Design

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

**Lessons Learned:** Small contracts make extension points clearer than
mode-specific branches in the quiz engine. Existing sample data should be
checked against the requested schema before finalizing loader rules. Test
seams should be designed into UI and randomness dependencies, and diagrams
should use formats supported by the project viewer.

---

### [Date] - [Brief Description]

**Context:** 

**AI Tool Used:** 

**Prompt/Request:** 

**AI Response:** 

**Changes Made:** 

**Reasoning:** 

**Outcome:** 

**Lessons Learned:** 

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
