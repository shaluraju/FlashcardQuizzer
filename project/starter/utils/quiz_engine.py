"""Coordinate card selection, answer checking, feedback, and history."""

from typing import FrozenSet, List, Set, Sequence

from .answer_checker import answers_match
from .errors import StrategyError
from .history_store import HistoryStore
from .models import Flashcard, QuizAttempt, QuizHistory, QuizResult
from .selection_strategy import SelectionStrategy
from .stats import summarize_attempts
from .ui import QuizUI


class QuizEngine:
    """Run one quiz session without owning terminal formatting or input."""

    def __init__(
        self,
        strategy: SelectionStrategy,
        ui: QuizUI,
        history_store: HistoryStore,
    ) -> None:
        """Store strategy, UI, and persistence dependencies for one session."""
        self._strategy = strategy
        self._ui = ui
        self._history_store = history_store

    def run(self, cards: Sequence[Flashcard], deck_id: str) -> QuizResult:
        """Run the strategy's schedule, persist misses, and summarize.

        Raises:
            StrategyError: The strategy returns a card outside the deck or
                repeats a card during this one-pass session.
            HistoryStoreError: Persisted history cannot be read or saved.
        """
        previously_missed: FrozenSet[str] = frozenset()
        if self._strategy.uses_previous_misses:
            previously_missed = self._history_store.load(deck_id)
        asked_ids: Set[str] = set()
        missed_ids: Set[str] = set()
        attempts: List[QuizAttempt] = []
        valid_card_ids = {card.card_id for card in cards}

        try:
            while True:
                history = QuizHistory(
                    asked_card_ids=frozenset(asked_ids),
                    missed_card_ids=frozenset(missed_ids),
                    previously_missed_card_ids=previously_missed,
                )
                card = self._strategy.select_next_card(cards, history)
                if card is None:
                    break
                if card.card_id not in valid_card_ids:
                    raise StrategyError(
                        "Selection strategy returned a card outside the deck"
                    )
                if card.card_id in asked_ids:
                    raise StrategyError(
                        "Selection strategy repeated a card in a one-pass quiz"
                    )

                asked_ids.add(card.card_id)
                submitted_answer = self._ui.ask_for_answer(card.front)
                correct = answers_match(submitted_answer, card.back)
                attempts.append(
                    QuizAttempt(
                        card_id=card.card_id,
                        front=card.front,
                        expected_answer=card.back,
                        submitted_answer=submitted_answer,
                        correct=correct,
                    )
                )
                if not correct:
                    missed_ids.add(card.card_id)
                self._ui.show_feedback(correct, card.back)
        except KeyboardInterrupt:
            if missed_ids:
                self._history_store.record_missed(
                    deck_id, frozenset(missed_ids)
                )
            raise

        result = summarize_attempts(attempts)
        self._ui.show_summary(result)
        if missed_ids or self._strategy.uses_previous_misses:
            self._history_store.record_missed(deck_id, frozenset(missed_ids))
        return result
