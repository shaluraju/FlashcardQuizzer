"""Adaptive card selection based on persisted and current-session misses."""

from typing import Optional, Sequence

from ..models import Flashcard, QuizHistory
from ..selection_strategy import QuizMode


class AdaptiveStrategy(QuizMode):
    """Repeat missed cards until correct, then continue in deck order."""

    @property
    def uses_previous_misses(self) -> bool:
        """Adaptive selection reads persisted misses from earlier sessions."""
        return True

    @property
    def allows_repeats(self) -> bool:
        """Adaptive review repeats missed cards until they are answered."""
        return True

    def select_next_card(
        self,
        cards: Sequence[Flashcard],
        history: QuizHistory,
    ) -> Optional[Flashcard]:
        """Return an unresolved missed card or the next unanswered card."""
        remaining = [
            card
            for card in cards
            if card.card_id not in history.correctly_answered_card_ids
        ]
        if not remaining:
            return None

        missed_ids = (
            history.previously_missed_card_ids | history.missed_card_ids
        ) - history.correctly_answered_card_ids
        return next(
            (card for card in remaining if card.card_id in missed_ids),
            remaining[0],
        )
