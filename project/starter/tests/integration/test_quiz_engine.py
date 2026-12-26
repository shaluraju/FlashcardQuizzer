"""Integration tests for quiz selection, feedback, and persistence."""

from typing import FrozenSet, List, Optional, Sequence

import pytest

from utils.errors import StrategyError
from utils.history_store import MissedTermsStore
from utils.models import Flashcard, QuizHistory, QuizResult
from utils.quiz_engine import QuizEngine
from utils.selection_strategy import SelectionStrategy
from utils.strategies import AdaptiveStrategy, SequentialStrategy


class FakeUI:
    """Queue answers and record user-facing interactions."""

    def __init__(self, answers: Sequence[str]) -> None:
        self.answers = list(answers)
        self.prompts: List[str] = []
        self.feedback: List[tuple[bool, str]] = []
        self.summary: Optional[QuizResult] = None

    def ask_for_answer(self, front: str) -> str:
        self.prompts.append(front)
        return self.answers.pop(0)

    def show_feedback(self, correct: bool, expected_answer: str) -> None:
        self.feedback.append((correct, expected_answer))

    def show_summary(self, result: QuizResult) -> None:
        self.summary = result


class FakeHistoryStore:
    """Keep history calls observable without filesystem access."""

    def __init__(self, previous: FrozenSet[str] = frozenset()) -> None:
        self.previous = previous
        self.loaded_deck: Optional[str] = None
        self.saved: List[tuple[str, FrozenSet[str]]] = []

    def load(self, deck_id: str) -> FrozenSet[str]:
        self.loaded_deck = deck_id
        return self.previous

    def record_missed(self, deck_id: str, card_ids: FrozenSet[str]) -> None:
        self.saved.append((deck_id, card_ids))


class OffDeckStrategy(SelectionStrategy):
    """Return a card that does not belong to the input deck."""

    def select_next_card(
        self, cards: Sequence[Flashcard], history: QuizHistory
    ) -> Optional[Flashcard]:
        return Flashcard("off-deck", "Outside", "Answer")


class RepeatingStrategy(SelectionStrategy):
    """Always return the first card to exercise repeat protection."""

    def select_next_card(
        self, cards: Sequence[Flashcard], history: QuizHistory
    ) -> Optional[Flashcard]:
        return cards[0] if cards else None


def test_engine_tracks_feedback_summary_and_persisted_misses(
    sample_cards,
) -> None:
    ui = FakeUI(
        ["hyper text transfer protocol", "incorrect", "centralprocessingunit"]
    )
    store = FakeHistoryStore(frozenset({"older-card"}))
    engine = QuizEngine(SequentialStrategy(), ui, store)

    result = engine.run(sample_cards, "deck-a")

    assert result.total_questions == 3
    assert result.correct_answers == 2
    assert result.missed_terms == ("DNS",)
    assert ui.feedback == [
        (True, "Hypertext Transfer Protocol"),
        (False, "Domain Name System"),
        (True, "Central Processing Unit"),
    ]
    assert ui.summary == result
    assert store.loaded_deck == "deck-a"
    assert store.saved == [("deck-a", frozenset({"card-b"}))]


def test_engine_adaptive_mode_uses_persisted_misses_first(
    sample_cards,
) -> None:
    ui = FakeUI(
        [
            "Central Processing Unit",
            "Hypertext Transfer Protocol",
            "Domain Name System",
        ]
    )
    store = FakeHistoryStore(frozenset({"card-c"}))
    engine = QuizEngine(AdaptiveStrategy(), ui, store)

    engine.run(sample_cards, "deck-a")

    assert ui.prompts[0] == "CPU"


def test_engine_returns_empty_summary_for_empty_deck() -> None:
    ui = FakeUI([])
    store = FakeHistoryStore()

    engine = QuizEngine(SequentialStrategy(), ui, store)
    result = engine.run((), "empty-deck")

    assert result.total_questions == 0
    assert result.accuracy_percent == 0.0
    assert store.saved == []
    assert ui.summary == result


def test_engine_rejects_strategy_card_outside_deck(sample_cards) -> None:
    engine = QuizEngine(OffDeckStrategy(), FakeUI([]), FakeHistoryStore())

    with pytest.raises(StrategyError, match="outside the deck"):
        engine.run(sample_cards, "deck-a")


def test_engine_rejects_strategy_repeating_a_card(sample_cards) -> None:
    engine = QuizEngine(
        RepeatingStrategy(), FakeUI(["answer"]), FakeHistoryStore()
    )

    with pytest.raises(StrategyError, match="repeated a card"):
        engine.run(sample_cards, "deck-a")


def test_engine_with_real_history_store_persists_bad_answer(
    sample_cards, tmp_path
) -> None:
    store = MissedTermsStore(tmp_path / "missed_terms.json")
    ui = FakeUI(["wrong", "Domain Name System", "Central Processing Unit"])
    engine = QuizEngine(SequentialStrategy(), ui, store)
    result = engine.run(sample_cards, "deck-a")

    assert store.load("deck-a") == frozenset({"card-a"})
    assert result.missed_terms == ("HTTP",)
