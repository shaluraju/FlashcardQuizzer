"""Required acceptance tests for JSON flashcard loading."""

import json
from pathlib import Path

import pytest

from utils.data_loader import JSONFlashcardDataLoader
from utils.errors import DeckJSONError, DeckValidationError


def test_load_valid_flashcards_array(deck_dir: Path) -> None:
    # Arrange
    (deck_dir / "array.json").write_text(
        json.dumps([{"front": "Q", "back": "A"}]), encoding="utf-8"
    )

    # Act
    cards = JSONFlashcardDataLoader().load("array.json")

    # Assert
    assert len(cards) == 1
    assert (cards[0].front, cards[0].back) == ("Q", "A")


def test_load_invalid_json(deck_dir: Path) -> None:
    # Arrange
    (deck_dir / "broken.json").write_text("[{bad json]", encoding="utf-8")

    # Act / Assert
    with pytest.raises(DeckJSONError, match="malformed JSON"):
        JSONFlashcardDataLoader().load("broken.json")


def test_load_missing_required_field(deck_dir: Path) -> None:
    # Arrange
    (deck_dir / "missing-back.json").write_text(
        json.dumps([{"front": "Q"}]), encoding="utf-8"
    )

    # Act / Assert
    with pytest.raises(DeckValidationError, match="Back"):
        JSONFlashcardDataLoader().load("missing-back.json")
