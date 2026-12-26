"""Cross-session behavior of adaptive selection and history persistence."""

import json
import subprocess
import sys
from pathlib import Path
from typing import Tuple

import pytest

from tests.integration.test_quiz_engine import FakeUI
from utils.history_store import MissedTermsStore
from utils.models import Flashcard
from utils.quiz_engine import QuizEngine
from utils.strategies import AdaptiveStrategy, SequentialStrategy


def test_missed_card_is_asked_first_in_next_adaptive_session(
    tmp_path: Path, sample_cards: Tuple[Flashcard, ...]
) -> None:
    """A real persisted miss should lead the next adaptive session."""
    # Arrange
    store = MissedTermsStore(tmp_path / "history.json")
    missed_card = sample_cards[2]
    first_answers = [
        "wrong" if card == missed_card else card.back for card in sample_cards
    ]
    first_ui = FakeUI(first_answers)
    first_engine = QuizEngine(SequentialStrategy(), first_ui, store)

    # Act
    first_engine.run(sample_cards, "deck")
    second_ui = FakeUI(
        [missed_card.back]
        + [card.back for card in sample_cards if card != missed_card]
    )
    second_engine = QuizEngine(AdaptiveStrategy(), second_ui, store)
    second_engine.run(sample_cards, "deck")

    # Assert
    assert second_ui.prompts[0] == missed_card.front


def test_two_decks_do_not_share_adaptive_history(
    tmp_path: Path, sample_cards: Tuple[Flashcard, ...]
) -> None:
    """Missed IDs for one deck must not reorder another deck's session."""
    # Arrange
    store = MissedTermsStore(tmp_path / "history.json")
    store.record_missed("deck-a", frozenset({sample_cards[2].card_id}))
    ui = FakeUI([card.back for card in sample_cards])
    engine = QuizEngine(AdaptiveStrategy(), ui, store)

    # Act
    engine.run(sample_cards, "deck-b")

    # Assert
    assert ui.prompts[0] == sample_cards[0].front
    assert store.load("deck-b") == frozenset()


@pytest.mark.parametrize(
    ("mode", "expected_exit_code"),
    [("adaptive", 1), ("sequential", 0), ("random", 0)],
)
def test_corrupt_history_only_blocks_adaptive_mode(
    tmp_path: Path,
    isolated_app: Path,
    mode: str,
    expected_exit_code: int,
) -> None:
    """Sequential and random quizzes should not depend on adaptive history."""
    # Arrange
    history_path = tmp_path / "corrupt-history.json"
    history_path.write_text("not json", encoding="utf-8")
    deck = [
        {"front": "Q1", "back": "same answer"},
        {"front": "Q2", "back": "same answer"},
        {"front": "Q3", "back": "same answer"},
    ]
    (isolated_app / "data" / "small.json").write_text(
        json.dumps(deck), encoding="utf-8"
    )
    answers = "same answer\n" * len(deck)
    command = [
        sys.executable,
        "main.py",
        "--file",
        "data/small.json",
        "--mode",
        mode,
        "--history-file",
        str(history_path),
    ]

    # Act
    completed = subprocess.run(
        command,
        cwd=isolated_app,
        input=answers,
        capture_output=True,
        check=False,
        text=True,
        timeout=20,
    )

    # Assert
    assert completed.returncode == expected_exit_code
    assert "Traceback" not in completed.stderr
    if mode == "adaptive":
        assert "Error:" in completed.stderr
        assert "adaptive history" in completed.stderr
    else:
        assert "Quiz Summary" in completed.stdout
