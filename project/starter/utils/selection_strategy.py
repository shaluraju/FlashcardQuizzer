"""Abstract interface for selecting the next card in a quiz session."""

from abc import ABC, abstractmethod
from typing import Optional, Sequence

from .models import Flashcard, QuizHistory


class SelectionStrategy(ABC):
    """Select cards without owning input/output or answer evaluation.

    Implementations must return only a card from ``cards`` and should use
    ``history.asked_card_ids`` to avoid repeating a card during a one-pass
    session. Adaptive implementations may use persisted prior misses to rank
    unasked cards. The strategy returns ``None`` when its schedule is complete.
    """

    @property
    def uses_previous_misses(self) -> bool:
        """Whether this strategy needs persisted history for selection."""
        return False

    @abstractmethod
    def select_next_card(
        self,
        cards: Sequence[Flashcard],
        history: QuizHistory,
    ) -> Optional[Flashcard]:
        """Return the next card according to this strategy's policy.

        Args:
            cards: Complete validated deck for the current session.
            history: Current-session attempts plus persisted prior misses.

        Returns:
            The next card, which must be an object from ``cards``, or ``None``
            when the strategy has no more cards to schedule.

        Raises:
            StrategyError: A concrete strategy cannot honor its configured
                policy or receives inconsistent history.
        """
        raise NotImplementedError
