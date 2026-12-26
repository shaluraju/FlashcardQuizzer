"""Tests for stable, path-independent deck identifiers."""

import re
from pathlib import Path

import pytest

from main import _deck_id


def test_data_prefix_and_data_relative_path_share_id(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The loader's two supported aliases should identify the same deck."""
    # Arrange
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "x.json").write_text("[]", encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    # Act
    prefixed_id = _deck_id("data/x.json")
    data_relative_id = _deck_id("x.json")

    # Assert
    assert prefixed_id == data_relative_id


def test_deck_id_is_short_hex_and_does_not_expose_path(tmp_path: Path) -> None:
    """IDs should be opaque, fixed length, and distinct for distinct files."""
    # Arrange
    first_path = tmp_path / "private" / "deck-a.json"
    second_path = tmp_path / "private" / "deck-b.json"

    # Act
    first_id = _deck_id(str(first_path))
    second_id = _deck_id(str(second_path))

    # Assert
    assert re.fullmatch(r"[0-9a-f]{16}", first_id) is not None
    assert re.fullmatch(r"[0-9a-f]{16}", second_id) is not None
    assert first_id != second_id
    assert "private" not in first_id
    assert "deck-a.json" not in first_id


def test_equivalent_relative_paths_are_stable_across_working_directories(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Changing cwd should not change the ID for the same resolved deck."""
    # Arrange
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "x.json").write_text("[]", encoding="utf-8")
    monkeypatch.chdir(tmp_path)

    # Act
    from_project_root = _deck_id("data/x.json")
    monkeypatch.chdir(data_dir)
    from_data_dir = _deck_id("x.json")

    # Assert
    assert from_project_root == from_data_dir
