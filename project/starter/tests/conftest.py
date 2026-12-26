"""Shared pytest fixtures for FlashcardQuizzer unit and integration tests."""

from pathlib import Path
from typing import Tuple

import pytest

from utils import data_loader
from utils.models import Flashcard


@pytest.fixture
def sample_cards() -> Tuple[Flashcard, ...]:
    """Return a small stable deck for strategy and engine tests."""
    return (
        Flashcard("card-a", "HTTP", "Hypertext Transfer Protocol"),
        Flashcard("card-b", "DNS", "Domain Name System"),
        Flashcard("card-c", "CPU", "Central Processing Unit"),
    )


@pytest.fixture
def deck_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point the loader at an isolated temporary data directory."""
    base_dir = tmp_path / "data"
    base_dir.mkdir()
    monkeypatch.setattr(data_loader, "DECK_BASE_DIR", base_dir)
    return base_dir
