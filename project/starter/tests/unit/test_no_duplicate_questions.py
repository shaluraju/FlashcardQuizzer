"""Regression tests for canonical duplicate-card handling.

Cards with the same front but different backs are considered ambiguous. The
loader should reject that deck rather than silently merging the answers.
"""

import json
from pathlib import Path
import subprocess
import sys

import pytest

from tests.integration.test_quiz_engine import FakeHistoryStore, FakeUI
from utils.data_loader import JSONFlashcardDataLoader
from utils.errors import DeckValidationError
from utils.quiz_engine import QuizEngine
from utils.selection_strategy import SelectionStrategy
from utils.strategies import (
    AdaptiveStrategy,
    RandomStrategy,
    SequentialStrategy,
)


def _write_deck(path: Path, cards: list[dict[str, str]]) -> None:
    path.write_text(json.dumps(cards, ensure_ascii=False), encoding="utf-8")


def test_loader_keeps_first_copy_of_identical_cards(deck_dir: Path) -> None:
    """Exact duplicates collapse to their first source occurrence."""
    # Arrange
    _write_deck(
        deck_dir / "duplicates.json",
        [
            {"front": "API", "back": "Application Programming Interface"},
            {"front": "API", "back": "Application Programming Interface"},
        ],
    )

    # Act
    cards = JSONFlashcardDataLoader().load("duplicates.json")

    # Assert
    assert len(cards) == 1
    assert cards[0].front == "API"


@pytest.mark.parametrize(
    "cards",
    [
        [
            {"front": "API", "back": "Application Programming Interface"},
            {
                "front": " api ",
                "back": "application  programming interface",
            },
        ],
        [
            {"front": "Straße", "back": "Antwort"},
            {"front": "STRASSE", "back": "antwort"},
        ],
        [
            {"front": "💡 Question", "back": "✅ Answer"},
            {"front": "💡 Question", "back": "✅ Answer"},
        ],
    ],
)
def test_loader_collapses_case_and_whitespace_equivalent_cards(
    deck_dir: Path, cards: list[dict[str, str]]
) -> None:
    """Duplicate canonicalization handles case, spaces, Unicode, and emoji."""
    # Arrange
    _write_deck(deck_dir / "equivalent.json", cards)

    # Act
    loaded = JSONFlashcardDataLoader().load("equivalent.json")

    # Assert
    assert len(loaded) == 1


def test_loader_rejects_same_front_with_different_backs(
    deck_dir: Path,
) -> None:
    """Conflicting answers for one prompt are rejected as an ambiguous deck."""
    # Arrange
    _write_deck(
        deck_dir / "conflicting.json",
        [
            {"front": "API", "back": "Application Programming Interface"},
            {"front": "API", "back": "Advanced Programming Interface"},
        ],
    )

    # Act / Assert
    with pytest.raises(DeckValidationError, match="same front"):
        JSONFlashcardDataLoader().load("conflicting.json")


def test_loader_preserves_first_occurrence_order(deck_dir: Path) -> None:
    """Deduplication should preserve source order and the first card value."""
    # Arrange
    _write_deck(
        deck_dir / "ordered.json",
        [
            {"front": "B", "back": "first B"},
            {"front": "A", "back": "only A"},
            {"front": " b ", "back": "FIRST B"},
        ],
    )

    # Act
    cards = JSONFlashcardDataLoader().load("ordered.json")

    # Assert
    assert [(card.front, card.back) for card in cards] == [
        ("B", "first B"),
        ("A", "only A"),
    ]


def test_all_identical_source_cards_leave_one_nonempty_card(
    deck_dir: Path,
) -> None:
    """A deck of only duplicates still loads as one usable card."""
    # Arrange
    _write_deck(
        deck_dir / "all-same.json",
        [{"front": "Q", "back": "A"}] * 4,
    )

    # Act
    cards = JSONFlashcardDataLoader().load("all-same.json")

    # Assert
    assert len(cards) == 1
    assert cards[0].card_id


def test_card_ids_are_unique_after_duplicate_removal(deck_dir: Path) -> None:
    """Remaining cards keep unique IDs for strategy history tracking."""
    # Arrange
    _write_deck(
        deck_dir / "unique-ids.json",
        [
            {"front": "A", "back": "1"},
            {"front": "A", "back": "1"},
            {"front": "B", "back": "2"},
        ],
    )

    # Act
    cards = JSONFlashcardDataLoader().load("unique-ids.json")

    # Assert
    ids = [card.card_id for card in cards]
    assert len(ids) == len(set(ids))
    assert len(cards) == 2


@pytest.mark.parametrize(
    "strategy_type",
    [SequentialStrategy, RandomStrategy, AdaptiveStrategy],
)
def test_strategy_full_pass_does_not_ask_duplicate_fronts(
    deck_dir: Path, strategy_type: type[SelectionStrategy]
) -> None:
    """Each mode should ask each normalized question at most once."""
    # Arrange
    _write_deck(
        deck_dir / "strategy-duplicates.json",
        [
            {"front": "API", "back": "Application Programming Interface"},
            {"front": " api ", "back": "application programming interface"},
            {"front": "DNS", "back": "Domain Name System"},
        ],
    )
    cards = JSONFlashcardDataLoader().load("strategy-duplicates.json")
    ui = FakeUI([card.back for card in cards])
    engine = QuizEngine(strategy_type(), ui, FakeHistoryStore())

    # Act
    result = engine.run(cards, "deck")

    # Assert
    assert len(ui.prompts) == len(set(ui.prompts))
    assert result.total_questions == len(set(ui.prompts))


def test_cli_summary_counts_unique_questions_in_duplicate_deck(
    isolated_app: Path, tmp_path: Path
) -> None:
    """A full CLI run reports the deduplicated deck size."""
    # Arrange
    _write_deck(
        isolated_app / "data" / "duplicates.json",
        [
            {"front": "API", "back": "Application Programming Interface"},
            {"front": "API", "back": "Application Programming Interface"},
        ],
    )
    command = [
        sys.executable,
        "main.py",
        "--file",
        "data/duplicates.json",
        "--mode",
        "sequential",
        "--history-file",
        str(tmp_path / "history.json"),
    ]

    # Act
    completed = subprocess.run(
        command,
        cwd=isolated_app,
        input=(
            "Application Programming Interface\n"
            "Application Programming Interface\n"
        ),
        capture_output=True,
        check=False,
        text=True,
        timeout=20,
    )

    # Assert
    assert completed.returncode == 0
    assert "Total Questions" in completed.stdout
    summary_line = next(
        line
        for line in completed.stdout.splitlines()
        if "Total Questions" in line
    )
    assert summary_line.split("|")[2].strip() == "1"
