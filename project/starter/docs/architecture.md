# FlashcardQuizzer Architecture and Interfaces

This document describes the module boundaries and contracts for the current
implementation. `main.py` and the modules in `utils/` contain the application
layer. The unit and integration test files shown below cover the loader,
strategies, history, UI, stats, quiz engine, deck identifiers, and CLI.

## Project structure

```text
project/starter/
├── main.py
├── data/
│   ├── glossary.json
│   └── python_basics.json
├── missed_terms.json                 # Created at runtime; may not exist yet
├── utils/
│   ├── __init__.py
│   ├── answer_checker.py
│   ├── data_loader.py
│   ├── errors.py
│   ├── history_store.py
│   ├── models.py
│   ├── quiz_engine.py
│   ├── selection_strategy.py
│   ├── stats.py
│   ├── strategy_factory.py
│   ├── ui.py
│   └── strategies/
│       ├── __init__.py
│       ├── adaptive.py
│       ├── random_order.py
│       └── sequential.py
├── docs/
│   ├── architecture.md
│   ├── ai_edit_log.md
│   ├── design_patterns.md
│   ├── coverage_report.md
│   ├── project_report.md
│   └── report_template.md
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── unit/
    │   ├── __init__.py
    │   ├── test_answer_checker.py
    │   ├── test_data_loader.py
    │   ├── test_deck_id.py
    │   ├── test_flashcard_loader.py
    │   ├── test_history_store.py
    │   ├── test_no_duplicate_questions.py
    │   ├── test_quiz_modes.py
    │   ├── test_strategies.py
    │   ├── test_stats.py
    │   └── test_ui.py
    └── integration/
        ├── __init__.py
        ├── test_adaptive_sessions.py
        ├── test_integration.py
        ├── test_quiz_engine.py
        └── test_cli.py
```

`missed_terms.json` is user data, so the application creates it on first write
and handles its absence as an empty history. It is ignored by the starter's
`.gitignore` file.

## Module responsibilities

| Module | Responsibility |
| --- | --- |
| `main.py` | Parse `--file`, `--mode`, `--stats`, and history options, construct dependencies, run the session, and turn expected exceptions into concise CLI errors. |
| `models.py` | Immutable typed values: `Flashcard`, `QuizHistory`, attempts, and final results. |
| `errors.py` | Application exception hierarchy used at module boundaries. |
| `data_loader.py` | ABC and JSON implementation for loading/validating decks; confines paths to `data/`, caps file size and card count, and normalizes input into `Flashcard` values. |
| `history_store.py` | Read/write per-deck missed card IDs in `missed_terms.json` with atomic writes; no UI behavior. The engine saves at the end of a session and on Ctrl+C. Adaptive mode keeps earlier misses that are still unresolved, while sequential and random runs replace the deck's saved misses with their own. |
| `selection_strategy.py` | `QuizMode` ABC for selecting the next card, declaring repeat support, and identifying use of prior-session history; exports `SelectionStrategy` as a compatibility alias. |
| `strategies/sequential.py` | Return the first card not yet asked in the current session. |
| `strategies/random_order.py` | Return an unasked card in seeded/shuffled order. |
| `strategies/adaptive.py` | Prioritize missed cards, repeat them until they are answered correctly, then return the next unanswered card. |
| `strategy_factory.py` | Convert validated CLI mode strings into strategy instances. |
| `answer_checker.py` | Compare the submitted answer with the card back after case-folding and removing whitespace. |
| `quiz_engine.py` | Coordinate strategy, answer checking, history updates, and session result creation. It does not call `input()` or `print()`. |
| `stats.py` | Calculate question count, correct count, accuracy, and distinct missed terms. |
| `ui.py` | Console prompts, green/red immediate feedback in interactive terminals, and final summary rendering. |

## Architecture diagrams

### Components and data flow

`main.py` is the composition root. The engine depends on interfaces for card
selection, persistence, and terminal interaction; it does not depend on a
particular strategy or terminal implementation.

```mermaid
flowchart TD
    Args[CLI arguments] --> Main[main.py]
    Deck[(Flashcard JSON)] --> Loader[FlashcardDataLoader]
    Loader --> Cards[Flashcard models]
    Missed[(missed_terms.json)] <--> History[HistoryStore]
    Main --> Factory[StrategyFactory]
    Factory --> Strategy[QuizMode ABC]
    Main --> Engine[QuizEngine]
    Cards --> Engine
    History --> Engine
    Strategy --> Engine
    UI[ConsoleUI] <--> Engine
    Engine --> Results[Session results]
    Results --> Stats[Stats calculator]
    Stats --> UI
    Main --> Errors[CLI error handler]
    Loader -. expected errors .-> Errors
    History -. expected errors .-> Errors
```

### Quiz session sequence

The session history is updated after each answer. The same strategy interface
can therefore select subsequent cards from current-session state. Only
adaptive mode loads prior-session missed-card IDs. At session completion, the
summary is rendered before history is saved; a keyboard interruption saves
misses from already answered cards before it is re-raised.

```mermaid
flowchart TD
    Start([Start CLI]) --> LoadDeck[Load and validate JSON deck]
    LoadDeck --> IsAdaptive{Adaptive mode?}
    IsAdaptive -- Yes --> LoadHistory[Load prior missed-card IDs]
    IsAdaptive -- No --> Select[Strategy selects next card]
    LoadHistory --> Select
    Select --> HasCard{Card available?}
    HasCard -- No --> Summarize[Calculate session stats]
    HasCard -- Yes --> Ask[UI displays Front and reads answer]
    Ask --> ExitCheck{Answer is exit?}
    ExitCheck -- Yes --> Summarize
    ExitCheck -- No --> Compare[Compare answer ignoring case and whitespace]
    Compare --> Feedback[UI displays immediate feedback]
    Feedback --> Update[Update session history]
    Update --> Select
    Summarize --> Render[UI renders final summary]
    Render --> Save[Persist unresolved misses]
    Save --> Done([End])
```

### Strategy extension points

Concrete strategies share the ABC contract. The factory selects the
implementation from a CLI mode name, and `main.py` passes the strategy, UI and
history store to the `QuizEngine` constructor. Adding a mode does not require
branches in the engine. `SpacedRepetitionStrategy` is a planned extension and
is not implemented yet.

```mermaid
classDiagram
    class QuizMode {
        <<abstract>>
        +select_next_card(cards, history) Flashcard or None
        +allows_repeats bool
        +uses_previous_misses bool
    }
    class SequentialStrategy
    class RandomStrategy
    class AdaptiveStrategy
    class SpacedRepetitionStrategy {
        <<planned>>
    }
    class StrategyFactory {
        +create(mode) QuizMode
    }
    class QuizEngine {
        -strategy QuizMode
        -ui QuizUI
        -history_store HistoryStore
        +run(cards, deck_id) QuizResult
    }

    QuizMode <|.. SequentialStrategy
    QuizMode <|.. RandomStrategy
    QuizMode <|.. AdaptiveStrategy
    QuizMode <|.. SpacedRepetitionStrategy
    StrategyFactory ..> QuizMode : creates
    QuizEngine --> QuizMode : calls
```

## Typed interfaces

### Core values

`utils/models.py` defines:

```python
@dataclass(frozen=True, slots=True)
class Flashcard:
    card_id: str
    front: str
    back: str

@dataclass(frozen=True, slots=True)
class QuizHistory:
    asked_card_ids: FrozenSet[str]
    missed_card_ids: FrozenSet[str]
    previously_missed_card_ids: FrozenSet[str]
    correctly_answered_card_ids: FrozenSet[str]
```

`card_id` must be stable across launches and deck reordering. The JSON loader
derives it from a hash of normalized front/back content. Duplicate cards are
removed after canonicalization so IDs remain unique. `asked_card_ids`,
`missed_card_ids`, and `correctly_answered_card_ids` describe current-session
activity; `previously_missed_card_ids` comes from the history store.

### Selection strategy ABC

The abstract `QuizMode` contract is in `utils/selection_strategy.py`; the
`SelectionStrategy` name remains as a compatibility alias:

```python
class QuizMode(ABC):
    @abstractmethod
    def select_next_card(
        self,
        cards: Sequence[Flashcard],
        history: QuizHistory,
    ) -> Optional[Flashcard]:
        """Return a member of cards, or None when this schedule is complete.

        Raise StrategyError for inconsistent history or an invalid strategy
        configuration. Do not perform console I/O or mutate the input deck.
        """
```

The interface treats selection as a decision based on the deck and history.
Sequential and random strategies return each card once. Adaptive mode
prioritizes missed cards and repeats each one until it is answered correctly,
then moves to the next unanswered card. The learner can type `exit` or press
Ctrl+C to leave a review loop. The engine permits repeats only from strategies
that declare `allows_repeats`.

### Loader ABC

The concrete ABC is in `utils/data_loader.py`:

```python
class FlashcardDataLoader(ABC):
    @abstractmethod
    def load(self, file_path: DeckPath) -> Sequence[Flashcard]:
        """Return validated cards in source order.

        Raise DeckFileNotFoundError for a missing/unreadable path,
        DeckJSONError for invalid JSON/text encoding, or DeckValidationError
        for a valid JSON value that does not satisfy the deck schema.
        """
```

`JSONFlashcardDataLoader` accepts the two starter envelope shapes (a list of
cards or an object with a `cards` list), then normalizes card keys. It accepts
either `Front`/`Back` or `front`/`back` as a complete pair so the current sample
data and requested schema both work; it rejects missing or mixed pairs. It
validates the root and card fields, limits decks to 10 MB and 10,000 cards, and
resolves relative paths under `data/` before reading so absolute paths and
symlinks or `..` paths that escape that directory are rejected. Low-level file
and JSON errors are wrapped in the custom exceptions with their causes
preserved.

## Error contracts

`errors.py` provides `FlashcardQuizError` as the user-facing base class, plus
`DeckFileNotFoundError`, `DeckJSONError`, `DeckValidationError`,
`HistoryStoreError`, and `StrategyError`. Catch expected errors at the CLI
boundary. Do not catch arbitrary `Exception` there; programming defects should
remain visible during development and tests.

## Testing and patch targets

Use pytest fixtures in `tests/conftest.py` for a small deck, temporary JSON
files, and fake UI/history-store implementations. The current suite has 101
passing tests, 98% coverage across application modules, and 99% total coverage
with `--cov=.`. Keep coverage of success and error paths for each module as
implementation changes.

- **Loader:** `tmp_path` for valid and invalid deck files; assert custom
  exception types and useful messages.
- **Strategies:** assert selection order and that returned cards belong to the
  supplied deck. For randomness, inject a `random.Random` instance into
  `RandomStrategy` and pass a seeded instance in tests, avoiding global RNG
  patching. If the implementation uses a module-level RNG, patch the name where
  it is looked up: `utils.strategies.random_order.random`.
- **UI:** prefer constructor-injected `read_line` and `write_line` callables so
  tests can supply fakes. If the implementation calls built-ins directly,
  patch `utils.ui.input` / `utils.ui.print` (the names looked up by `ui.py`) and
  use `capsys` to check rendered output. Inject `use_color=True` to test ANSI
  feedback deterministically; default behavior enables color only for a TTY.
  Do not patch `builtins.input` globally when a module-local patch is possible.
- **Engine:** use fake UI and fake history store to test correct/incorrect
  answers, card order, immediate feedback, and final result without terminal
  interaction or filesystem writes.
- **CLI:** most CLI tests run `main.py` in a subprocess (`sys.executable`)
  with answers piped through stdin, then assert the exit code, summary output
  and user-facing errors for bad paths, malformed JSON, unsupported modes,
  `exit`, and `--stats`/`--no-stats`. Where a subprocess is not needed, patch
  dependency constructors at their lookup site in `main.py`.
- **Persistence:** use `tmp_path` for `missed_terms.json`; test first-run
  missing-file behavior, per-session replacement and clearing, malformed
  history, and write failures. Sequential and random selection do not load
  adaptive history; adaptive mode reports invalid history as a CLI error.
- **Deck IDs and duplicates:** test stable, path-independent IDs and ensure
  normalized duplicate cards are removed while conflicting answers for the
  same normalized front are rejected.

Run `python -m pytest --cov=utils --cov=main --cov-report=term-missing` during
implementation to review uncovered branches and maintain the 80% target.
