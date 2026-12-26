"""Tests for adaptive missed-card JSON persistence."""

from pathlib import Path

import pytest

from utils.errors import HistoryStoreError
from utils.history_store import MissedTermsStore


def test_missing_history_file_is_empty(tmp_path: Path) -> None:
    store = MissedTermsStore(tmp_path / "nested" / "missed_terms.json")

    assert store.load("deck-a") == frozenset()


def test_record_missed_replaces_each_deck_independently(
    tmp_path: Path,
) -> None:
    store = MissedTermsStore(tmp_path / "missed_terms.json")
    store.record_missed("deck-a", frozenset({"card-1", "card-2"}))
    store.record_missed("deck-a", frozenset({"card-3"}))
    store.record_missed("deck-b", frozenset({"card-x"}))

    assert store.load("deck-a") == frozenset({"card-3"})
    assert store.load("deck-b") == frozenset({"card-x"})


def test_record_empty_misses_does_not_create_file(tmp_path: Path) -> None:
    path = tmp_path / "missed_terms.json"
    MissedTermsStore(path).record_missed("deck-a", frozenset())

    assert not path.exists()


def test_record_empty_misses_clears_existing_deck_history(
    tmp_path: Path,
) -> None:
    store = MissedTermsStore(tmp_path / "missed_terms.json")
    store.record_missed("deck-a", frozenset({"card-1"}))

    store.record_missed("deck-a", frozenset())

    assert store.load("deck-a") == frozenset()


@pytest.mark.parametrize(
    "contents",
    [
        "not json",
        '{"version": 2, "decks": {}}',
        '{"version": 1, "decks": []}',
        '{"version": 1, "decks": {"deck-a": "card-1"}}',
        '{"version": 1, "decks": {"deck-a": [1]}}',
    ],
)
def test_malformed_or_invalid_history_raises_error(
    tmp_path: Path, contents: str
) -> None:
    path = tmp_path / "missed_terms.json"
    path.write_text(contents, encoding="utf-8")

    with pytest.raises(HistoryStoreError):
        MissedTermsStore(path).load("deck-a")


def test_write_failure_raises_history_store_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "missed_terms.json"
    store = MissedTermsStore(path)

    def fail_replace(self: Path, target: Path) -> Path:
        raise OSError("disk unavailable")

    monkeypatch.setattr(Path, "replace", fail_replace)
    with pytest.raises(
        HistoryStoreError, match="Cannot save adaptive history"
    ):
        store.record_missed("deck-a", frozenset({"card-1"}))

    assert not path.with_name(f".{path.name}.tmp").exists()
