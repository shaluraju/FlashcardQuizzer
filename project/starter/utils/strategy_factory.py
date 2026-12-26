"""Construct a card-selection strategy from the CLI mode name."""

from random import Random
from typing import Optional

from .errors import UnsupportedModeError
from .selection_strategy import SelectionStrategy
from .strategies import AdaptiveStrategy, RandomStrategy, SequentialStrategy


class StrategyFactory:
    """Map supported user-facing mode names to strategy objects."""

    def __init__(self, rng: Optional[Random] = None) -> None:
        """Store an optional random source for repeatable random-mode use."""
        self._rng = rng

    def create(self, mode: str) -> SelectionStrategy:
        """Create a strategy for ``mode`` or raise ``UnsupportedModeError``."""
        normalized = mode.strip().casefold()
        if normalized == "sequential":
            return SequentialStrategy()
        if normalized == "random":
            return RandomStrategy(self._rng)
        if normalized == "adaptive":
            return AdaptiveStrategy()
        raise UnsupportedModeError(
            f"Unsupported quiz mode '{mode}'. Choose sequential, random, "
            "or adaptive."
        )
