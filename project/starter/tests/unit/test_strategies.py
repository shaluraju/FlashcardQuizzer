"""Tests for sequential, random, adaptive strategies, and their factory."""

from random import Random

import pytest

from utils.errors import UnsupportedModeError
from utils.models import QuizHistory
from utils.strategies import (
    AdaptiveStrategy,
    RandomStrategy,
    SequentialStrategy,
)
from utils.strategy_factory import StrategyFactory


def test_sequential_strategy_selects_in_source_order(sample_cards) -> None:
    strategy = SequentialStrategy()
    history = QuizHistory()

    selected = [strategy.select_next_card(sample_cards, history)]
    history = QuizHistory(asked_card_ids=frozenset({selected[0].card_id}))
    selected.append(strategy.select_next_card(sample_cards, history))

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


def test_random_strategy_is_repeatable_with_seeded_rng(sample_cards) -> None:
    first = RandomStrategy(Random(13))
    second = RandomStrategy(Random(13))

    first_order = []
    second_order = []
    for strategy, order in ((first, first_order), (second, second_order)):
        asked = set()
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


def test_adaptive_strategy_prioritizes_persisted_misses(sample_cards) -> None:
    strategy = AdaptiveStrategy()
    history = QuizHistory(previously_missed_card_ids=frozenset({"card-c"}))

    assert strategy.select_next_card(sample_cards, history) == sample_cards[2]


def test_adaptive_strategy_uses_deck_order_when_no_prior_misses(
    sample_cards,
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
def test_factory_creates_registered_strategy(mode, expected_type) -> None:
    assert isinstance(StrategyFactory().create(mode), expected_type)


def test_factory_rejects_unknown_mode() -> None:
    with pytest.raises(UnsupportedModeError, match="Unsupported quiz mode"):
        StrategyFactory().create("spaced")
