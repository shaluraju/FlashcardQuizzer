"""Required acceptance tests for the quiz mode factory and adaptive review."""

from typing import FrozenSet, Sequence

from utils.models import Flashcard, QuizResult
from utils.quiz_engine import QuizEngine
from utils.selection_strategy import QuizMode
from utils.strategies import (
    AdaptiveStrategy,
    RandomStrategy,
    SequentialStrategy,
)
from utils.strategy_factory import StrategyFactory


class RecordingUI:
    """Keep submitted prompts observable in the adaptive behavior test."""

    def __init__(self, answers: Sequence[str]) -> None:
        self.answers = list(answers)
        self.asked_fronts: list[str] = []
        self.summary: QuizResult | None = None

    def ask_for_answer(self, front: str) -> str:
        self.asked_fronts.append(front)
        return self.answers.pop(0)

    def show_feedback(self, correct: bool, expected_answer: str) -> None:
        return None

    def show_summary(self, result: QuizResult) -> None:
        self.summary = result


class NoopHistoryStore:
    """Provide empty history for a standalone strategy behavior test."""

    def load(self, deck_id: str) -> FrozenSet[str]:
        return frozenset()

    def record_missed(self, deck_id: str, card_ids: FrozenSet[str]) -> None:
        return None


def test_quiz_mode_factory() -> None:
    # Arrange
    factory = StrategyFactory()

    # Act
    sequential = factory.create("sequential")
    random_mode = factory.create("random")
    adaptive = factory.create("adaptive")

    # Assert
    assert isinstance(sequential, SequentialStrategy)
    assert isinstance(random_mode, RandomStrategy)
    assert isinstance(adaptive, AdaptiveStrategy)
    assert isinstance(sequential, QuizMode)
    assert isinstance(random_mode, QuizMode)
    assert isinstance(adaptive, QuizMode)


def test_adaptive_mode_behavior(sample_cards: tuple[Flashcard, ...]) -> None:
    # Arrange
    ui = RecordingUI(
        [
            "wrong",
            sample_cards[0].back,
            sample_cards[1].back,
            sample_cards[2].back,
        ]
    )
    engine = QuizEngine(AdaptiveStrategy(), ui, NoopHistoryStore())

    # Act
    result = engine.run(sample_cards, "deck")

    # Assert
    assert ui.asked_fronts == ["HTTP", "HTTP", "DNS", "CPU"]
    assert result.total_questions == 4
    assert result.missed_terms == ("HTTP",)
    assert ui.summary == result
