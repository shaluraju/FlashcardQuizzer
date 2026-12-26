"""Random card selection with an injectable random number generator."""

from random import Random
from typing import Optional, Sequence

from ..models import Flashcard, QuizHistory
from ..selection_strategy import SelectionStrategy


class RandomStrategy(SelectionStrategy):
    """Choose uniformly from unasked cards using the supplied random source."""

    def __init__(self, rng: Optional[Random] = None) -> None:
        """Create the strategy with an optional repeatable random source."""
        self._rng = rng if rng is not None else Random()

    def select_next_card(
        self,
        cards: Sequence[Flashcard],
        history: QuizHistory,
    ) -> Optional[Flashcard]:
        """Choose one unasked card, or return ``None`` when done."""
        remaining = [
            card
            for card in cards
            if card.card_id not in history.asked_card_ids
        ]
        if not remaining:
            return None
        return self._rng.choice(remaining)
