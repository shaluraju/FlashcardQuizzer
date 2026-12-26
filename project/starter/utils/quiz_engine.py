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
                repeats a card without declaring repeat support.
            HistoryStoreError: Persisted history cannot be read or saved.
        """
        valid_card_ids = {card.card_id for card in cards}
        previously_missed: FrozenSet[str] = frozenset()
        if self._strategy.uses_previous_misses:
            previously_missed = (
                self._history_store.load(deck_id) & valid_card_ids
            )
        asked_ids: Set[str] = set()
        missed_ids: Set[str] = set()
        correctly_answered_ids: Set[str] = set()
        attempts: List[QuizAttempt] = []

        def unresolved_misses() -> FrozenSet[str]:
            return frozenset(
                (previously_missed | missed_ids) - correctly_answered_ids
            )

        try:
            while True:
                history = QuizHistory(
                    asked_card_ids=frozenset(asked_ids),
                    missed_card_ids=frozenset(missed_ids),
                    previously_missed_card_ids=previously_missed,
                    correctly_answered_card_ids=frozenset(
                        correctly_answered_ids
                    ),
                )
                card = self._strategy.select_next_card(cards, history)
                if card is None:
                    break
                if card.card_id not in valid_card_ids:
                    raise StrategyError(
                        "Selection strategy returned a card outside the deck"
                    )
                if (
                    card.card_id in asked_ids
                    and not self._strategy.allows_repeats
                ):
                    raise StrategyError(
                        "Selection strategy repeated a card without "
                        "declaring repeat support"
                    )

                asked_ids.add(card.card_id)
                submitted_answer = self._ui.ask_for_answer(card.front)
                if submitted_answer.strip().casefold() == "exit":
                    break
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
                else:
                    correctly_answered_ids.add(card.card_id)
                self._ui.show_feedback(correct, card.back)
        except KeyboardInterrupt:
            misses = unresolved_misses()
            if misses or self._strategy.uses_previous_misses:
                self._history_store.record_missed(deck_id, misses)
            raise

        result = summarize_attempts(attempts)
        self._ui.show_summary(result)
        misses = unresolved_misses()
        if misses or self._strategy.uses_previous_misses:
            self._history_store.record_missed(deck_id, misses)
        return result
