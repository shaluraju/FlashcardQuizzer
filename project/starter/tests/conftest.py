"""Shared pytest fixtures for FlashcardQuizzer unit and integration tests."""

from pathlib import Path
import shutil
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


@pytest.fixture
def isolated_app(tmp_path: Path) -> Path:
    """Copy only the CLI and app modules into a temporary runnable project."""
    starter_root = Path(__file__).resolve().parents[1]
    app_dir = tmp_path / "app"
    app_dir.mkdir()
    shutil.copy2(starter_root / "main.py", app_dir / "main.py")
    shutil.copytree(starter_root / "utils", app_dir / "utils")
    (app_dir / "data").mkdir()
    return app_dir
