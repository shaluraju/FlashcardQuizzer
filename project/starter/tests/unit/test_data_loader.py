"""Tests for JSON deck parsing, validation, and resource boundaries."""

import json
from pathlib import Path
from typing import Any

import pytest

from utils.data_loader import (
    MAX_CARDS_PER_DECK,
    MAX_DECK_FILE_SIZE_MB,
    JSONFlashcardDataLoader,
)
from utils.errors import (
    DeckFileNotFoundError,
    DeckJSONError,
    DeckValidationError,
)


def _write_json(path: Path, payload: Any) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def test_loads_lowercase_array_and_prefixed_path(deck_dir: Path) -> None:
    _write_json(
        deck_dir / "glossary.json", [{"front": "HTTP", "back": "Hypertext"}]
    )

    cards = JSONFlashcardDataLoader().load("data/glossary.json")

    assert len(cards) == 1
    assert cards[0].front == "HTTP"
    assert cards[0].back == "Hypertext"


def test_loads_title_case_wrapped_deck(deck_dir: Path) -> None:
    _write_json(
        deck_dir / "deck.json", {"cards": [{"Front": "Q", "Back": "A"}]}
    )

    cards = JSONFlashcardDataLoader().load("deck.json")

    assert cards[0].front == "Q"
    assert cards[0].back == "A"


def test_missing_file_raises_helpful_error(deck_dir: Path) -> None:
    with pytest.raises(
        DeckFileNotFoundError, match="Cannot read flashcard file"
    ):
        JSONFlashcardDataLoader().load("missing.json")


def test_absolute_path_is_rejected(deck_dir: Path, tmp_path: Path) -> None:
    outside = tmp_path / "outside.json"
    _write_json(outside, [{"front": "Q", "back": "A"}])

    with pytest.raises(DeckFileNotFoundError, match="must be relative"):
        JSONFlashcardDataLoader().load(outside)


def test_parent_traversal_is_rejected(deck_dir: Path) -> None:
    with pytest.raises(DeckFileNotFoundError, match="escapes"):
        JSONFlashcardDataLoader().load("../outside.json")


def test_symlink_to_file_outside_deck_dir_is_rejected(
    deck_dir: Path, tmp_path: Path
) -> None:
    outside = tmp_path / "outside.json"
    _write_json(outside, [{"front": "Q", "back": "A"}])
    link = deck_dir / "linked.json"
    try:
        link.symlink_to(outside)
    except OSError as exc:
        pytest.skip(f"symlinks unavailable: {exc}")

    with pytest.raises(DeckFileNotFoundError, match="escapes"):
        JSONFlashcardDataLoader().load("linked.json")


def test_file_size_limit_is_checked_before_json_parse(deck_dir: Path) -> None:
    oversized = deck_dir / "large.json"
    oversized.write_bytes(b" " * (MAX_DECK_FILE_SIZE_MB * 1024 * 1024 + 1))

    with pytest.raises(DeckValidationError, match="10 MB size limit"):
        JSONFlashcardDataLoader().load("large.json")


def test_malformed_json_raises_custom_error(deck_dir: Path) -> None:
    (deck_dir / "broken.json").write_text("[{bad json]", encoding="utf-8")

    with pytest.raises(DeckJSONError, match="malformed JSON"):
        JSONFlashcardDataLoader().load("broken.json")


def test_non_utf8_file_raises_json_error(deck_dir: Path) -> None:
    """Invalid UTF-8 bytes are reported as a deck decoding error."""
    # Arrange
    (deck_dir / "not-utf8.json").write_bytes(b"[{\xff}]")

    # Act / Assert
    with pytest.raises(DeckJSONError, match="not valid UTF-8"):
        JSONFlashcardDataLoader().load("not-utf8.json")


@pytest.mark.parametrize(
    "payload",
    [
        {"not_cards": []},
        {"cards": "not a list"},
        [],
        ["not an object"],
        [{"front": "only front"}],
        [{"Front": "mixed pair", "back": "answer"}],
        [{"front": 4, "back": "answer"}],
        [{"front": "question", "back": "   "}],
    ],
)
def test_invalid_shapes_and_fields_raise_validation_error(
    deck_dir: Path, payload: Any
) -> None:
    _write_json(deck_dir / "invalid.json", payload)

    with pytest.raises(DeckValidationError):
        JSONFlashcardDataLoader().load("invalid.json")


def test_card_count_limit_is_enforced(deck_dir: Path) -> None:
    cards = [
        {"front": f"Q{index}", "back": f"A{index}"}
        for index in range(MAX_CARDS_PER_DECK + 1)
    ]
    _write_json(deck_dir / "too-many.json", cards)

    with pytest.raises(DeckValidationError, match="10,000"):
        JSONFlashcardDataLoader().load("too-many.json")


def test_card_ids_are_stable_when_deck_is_reordered(deck_dir: Path) -> None:
    first = [{"front": "A", "back": "1"}, {"front": "B", "back": "2"}]
    second = list(reversed(first))
    _write_json(deck_dir / "first.json", first)
    _write_json(deck_dir / "second.json", second)
    loader = JSONFlashcardDataLoader()

    first_cards = loader.load("first.json")
    second_cards = loader.load("second.json")

    first_ids = {card.front: card.card_id for card in first_cards}
    second_ids = {card.front: card.card_id for card in second_cards}
    assert first_ids == second_ids


def test_distinct_cards_receive_distinct_ids(deck_dir: Path) -> None:
    _write_json(
        deck_dir / "distinct.json",
        [{"front": "Q1", "back": "A1"}, {"front": "Q2", "back": "A2"}],
    )

    cards = JSONFlashcardDataLoader().load("distinct.json")

    assert cards[0].card_id != cards[1].card_id
