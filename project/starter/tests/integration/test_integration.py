"""Required three-question end-to-end quiz session test."""

from typing import FrozenSet, Sequence

import pytest

from utils.models import Flashcard, QuizResult
from utils.quiz_engine import QuizEngine
from utils.strategies import SequentialStrategy


class SessionUI:
    """Supply answers and capture the final result for one full session."""

    def __init__(self, answers: Sequence[str]) -> None:
        self.answers = list(answers)
        self.summary: QuizResult | None = None

    def ask_for_answer(self, front: str) -> str:
        return self.answers.pop(0)

    def show_feedback(self, correct: bool, expected_answer: str) -> None:
        return None

    def show_summary(self, result: QuizResult) -> None:
        self.summary = result


class SessionHistory:
    """Capture the final missed-card set without file-system state."""

    def __init__(self) -> None:
        self.saved: FrozenSet[str] = frozenset()

    def load(self, deck_id: str) -> FrozenSet[str]:
        return frozenset()

    def record_missed(self, deck_id: str, card_ids: FrozenSet[str]) -> None:
        self.saved = card_ids


def test_full_session(sample_cards: tuple[Flashcard, ...]) -> None:
    # Arrange
    ui = SessionUI(
        [sample_cards[0].back, "wrong answer", sample_cards[2].back]
    )
    history = SessionHistory()
    engine = QuizEngine(SequentialStrategy(), ui, history)

    # Act
    result = engine.run(sample_cards, "three-card-deck")

    # Assert
    assert result.total_questions == 3
    assert result.correct_answers == 2
    assert result.accuracy_percent == pytest.approx(200 / 3)
    assert result.missed_terms == (sample_cards[1].front,)
    assert history.saved == frozenset({sample_cards[1].card_id})
    assert ui.summary == result
