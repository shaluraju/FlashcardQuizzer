"""Adaptive card selection based on persisted and current-session misses."""

from typing import Optional, Sequence

from ..models import Flashcard, QuizHistory
from ..selection_strategy import SelectionStrategy


class AdaptiveStrategy(SelectionStrategy):
    """Prioritize prior misses, then keep source order for other cards."""

    @property
    def uses_previous_misses(self) -> bool:
        """Adaptive selection reads persisted misses from earlier sessions."""
        return True

    def select_next_card(
        self,
        cards: Sequence[Flashcard],
        history: QuizHistory,
    ) -> Optional[Flashcard]:
        """Return a prioritized unasked card, or ``None`` when none remain."""
        remaining = [
            card
            for card in cards
            if card.card_id not in history.asked_card_ids
        ]
        if not remaining:
            return None

        missed_ids = (
            history.previously_missed_card_ids | history.missed_card_ids
        )
        return next(
            (card for card in remaining if card.card_id in missed_ids),
            remaining[0],
        )
