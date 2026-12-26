"""Sequential card selection."""

from typing import Optional, Sequence

from ..models import Flashcard, QuizHistory
from ..selection_strategy import SelectionStrategy


class SequentialStrategy(SelectionStrategy):
    """Select unasked cards in their original deck order."""

    def select_next_card(
        self,
        cards: Sequence[Flashcard],
        history: QuizHistory,
    ) -> Optional[Flashcard]:
        """Return the first unasked card, or ``None`` when all were asked."""
        return next(
            (
                card
                for card in cards
                if card.card_id not in history.asked_card_ids
            ),
            None,
        )
