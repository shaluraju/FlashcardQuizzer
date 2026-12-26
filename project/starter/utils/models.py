"""Core immutable value objects used by the quiz application."""

from dataclasses import dataclass
from typing import FrozenSet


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
    """

    asked_card_ids: FrozenSet[str] = frozenset()
    missed_card_ids: FrozenSet[str] = frozenset()
    previously_missed_card_ids: FrozenSet[str] = frozenset()
