"""Tests for sequential, random, adaptive strategies, and their factory."""

from random import Random

import pytest

from utils.errors import UnsupportedModeError
from utils.models import Flashcard, QuizHistory
from utils.selection_strategy import SelectionStrategy
from utils.strategies import (
    AdaptiveStrategy,
    RandomStrategy,
    SequentialStrategy,
)
from utils.strategy_factory import StrategyFactory


def test_sequential_strategy_selects_in_source_order(
    sample_cards: tuple[Flashcard, ...],
) -> None:
    strategy = SequentialStrategy()
    history = QuizHistory()

    first_card = strategy.select_next_card(sample_cards, history)
    assert first_card is not None
    selected = [first_card]
    history = QuizHistory(asked_card_ids=frozenset({first_card.card_id}))
    second_card = strategy.select_next_card(sample_cards, history)
    assert second_card is not None
    selected.append(second_card)

    assert [card.card_id for card in selected if card is not None] == [
        "card-a",
        "card-b",
    ]
    assert (
        strategy.select_next_card(
            sample_cards,
            QuizHistory(
                asked_card_ids=frozenset(card.card_id for card in sample_cards)
            ),
        )
        is None
    )


def test_random_strategy_is_repeatable_with_seeded_rng(
    sample_cards: tuple[Flashcard, ...],
) -> None:
    first = RandomStrategy(Random(13))
    second = RandomStrategy(Random(13))

    first_order: list[str] = []
    second_order: list[str] = []
    for strategy, order in ((first, first_order), (second, second_order)):
        asked: set[str] = set()
        while True:
            card = strategy.select_next_card(
                sample_cards, QuizHistory(asked_card_ids=frozenset(asked))
            )
            if card is None:
                break
            asked.add(card.card_id)
            order.append(card.card_id)

    assert first_order == second_order
    assert set(first_order) == {card.card_id for card in sample_cards}
    assert len(first_order) == len(sample_cards)
    assert len(first_order) == len(set(first_order))


def test_adaptive_strategy_prioritizes_persisted_misses(
    sample_cards: tuple[Flashcard, ...],
) -> None:
    strategy = AdaptiveStrategy()
    history = QuizHistory(previously_missed_card_ids=frozenset({"card-c"}))

    assert strategy.select_next_card(sample_cards, history) == sample_cards[2]


def test_adaptive_strategy_uses_deck_order_when_no_prior_misses(
    sample_cards: tuple[Flashcard, ...],
) -> None:
    assert (
        AdaptiveStrategy().select_next_card(sample_cards, QuizHistory())
        == sample_cards[0]
    )


@pytest.mark.parametrize(
    ("mode", "expected_type"),
    [
        ("sequential", SequentialStrategy),
        ("random", RandomStrategy),
        ("adaptive", AdaptiveStrategy),
        (" ADAPTIVE ", AdaptiveStrategy),
    ],
)
def test_factory_creates_registered_strategy(
    mode: str, expected_type: type[SelectionStrategy]
) -> None:
    assert isinstance(StrategyFactory().create(mode), expected_type)


def test_factory_rejects_unknown_mode() -> None:
    with pytest.raises(UnsupportedModeError, match="Unsupported quiz mode"):
        StrategyFactory().create("spaced")
