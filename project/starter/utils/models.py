"""Core immutable value objects used by the quiz application."""

from dataclasses import dataclass
from typing import FrozenSet, Tuple


@dataclass(frozen=True, slots=True)
class Flashcard:
    """One normalized flashcard from a deck.

    ``card_id`` must be stable across runs for the same card so persisted
    review history can refer to it. ``front`` and ``back`` are non-empty text.
    """

    card_id: str
    front: str
    back: str


@dataclass(frozen=True, slots=True)
class QuizHistory:
    """Selection-relevant history for a deck and the current quiz session.

    ``asked_card_ids`` contains cards already presented in this session.
    ``missed_card_ids`` contains cards answered incorrectly in this session.
    ``previously_missed_card_ids`` comes from the persisted history store and
    lets adaptive mode prioritize cards missed in an earlier session.
    ``correctly_answered_card_ids`` lets adaptive mode stop repeating a card
    after the learner answers it correctly.
    """

    asked_card_ids: FrozenSet[str] = frozenset()
    missed_card_ids: FrozenSet[str] = frozenset()
    previously_missed_card_ids: FrozenSet[str] = frozenset()
    correctly_answered_card_ids: FrozenSet[str] = frozenset()


@dataclass(frozen=True, slots=True)
class QuizAttempt:
    """One submitted answer and its grading outcome."""

    card_id: str
    front: str
    expected_answer: str
    submitted_answer: str
    correct: bool


@dataclass(frozen=True, slots=True)
class QuizResult:
    """Immutable record of all questions asked during one quiz session."""

    attempts: Tuple[QuizAttempt, ...]

    @property
    def total_questions(self) -> int:
        """Return the number of answers submitted in this session."""
        return len(self.attempts)

    @property
    def correct_answers(self) -> int:
        """Return the number of correct answers submitted in this session."""
        return sum(attempt.correct for attempt in self.attempts)

    @property
    def accuracy_percent(self) -> float:
        """Return correct answers as a percentage, or zero when empty."""
        if not self.attempts:
            return 0.0
        return self.correct_answers / self.total_questions * 100.0

    @property
    def missed_terms(self) -> Tuple[str, ...]:
        """Return incorrectly answered card fronts in first-miss order."""
        missed: list[str] = []
        seen: set[str] = set()
        for attempt in self.attempts:
            if not attempt.correct and attempt.card_id not in seen:
                missed.append(attempt.front)
                seen.add(attempt.card_id)
        return tuple(missed)
