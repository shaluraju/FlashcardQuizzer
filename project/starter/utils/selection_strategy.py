"""Abstract interface for selecting the next card in a quiz session."""

from abc import ABC, abstractmethod
from typing import Optional, Sequence

from .models import Flashcard, QuizHistory


class QuizMode(ABC):
    """Select cards without owning input/output or answer evaluation.

    Implementations must return only a card from ``cards``. Sequential and
    random strategies select each card once; adaptive selection may repeat
    missed cards until answered correctly. The strategy returns ``None`` when
    its schedule is complete.
    """

    @property
    def uses_previous_misses(self) -> bool:
        """Whether this strategy needs persisted history for selection."""
        return False

    @property
    def allows_repeats(self) -> bool:
        """Whether this strategy may select a card more than once."""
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


# Keep the original architecture name available to the engine and extensions.
SelectionStrategy = QuizMode
