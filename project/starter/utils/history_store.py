"""JSON persistence for adaptive quiz history."""

import json
from pathlib import Path
from typing import Dict, FrozenSet, Protocol, Set

from .errors import HistoryStoreError


class HistoryStore(Protocol):
    """Small persistence boundary required by the quiz engine."""

    def load(self, deck_id: str) -> FrozenSet[str]:
        """Return card IDs previously missed in the given deck."""
        ...

    def record_missed(self, deck_id: str, card_ids: FrozenSet[str]) -> None:
        """Persist missed card IDs for the given deck."""
        ...


class MissedTermsStore:
    """Persist card IDs missed by deck, using atomic replacement on writes."""

    def __init__(self, file_path: Path) -> None:
        """Create a store backed by ``file_path``."""
        self._file_path = file_path

    def load(self, deck_id: str) -> FrozenSet[str]:
        """Return prior missed IDs; a missing store means no history.

        Raises:
            HistoryStoreError: The file is unreadable, malformed, or has an
                unsupported data shape.
        """
        return frozenset(self._read_all().get(deck_id, set()))

    def record_missed(self, deck_id: str, card_ids: FrozenSet[str]) -> None:
        """Replace one deck's misses with the latest session's missed IDs.

        Raises:
            HistoryStoreError: Existing history cannot be read or the update
                cannot be written.
        """
        if not card_ids and not self._file_path.exists():
            return
        histories = self._read_all()
        histories[deck_id] = set(card_ids)
        self._write_all(histories)

    def _read_all(self) -> Dict[str, Set[str]]:
        """Read and validate all persisted histories."""
        if not self._file_path.exists():
            return {}
        try:
            raw_text = self._file_path.read_text(encoding="utf-8")
            payload = json.loads(raw_text)
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise HistoryStoreError(
                f"Cannot read adaptive history '{self._file_path}': {exc}"
            ) from exc

        if not isinstance(payload, dict) or payload.get("version") != 1:
            raise HistoryStoreError(
                f"Adaptive history '{self._file_path}' has an "
                "unsupported format"
            )
        raw_decks = payload.get("decks")
        if not isinstance(raw_decks, dict):
            raise HistoryStoreError(
                f"Adaptive history '{self._file_path}' must contain "
                "a 'decks' object"
            )

        histories: Dict[str, Set[str]] = {}
        for stored_deck_id, raw_card_ids in raw_decks.items():
            if not isinstance(stored_deck_id, str) or not isinstance(
                raw_card_ids, list
            ):
                raise HistoryStoreError(
                    f"Adaptive history '{self._file_path}' contains "
                    "an invalid deck entry"
                )
            if any(not isinstance(card_id, str) for card_id in raw_card_ids):
                raise HistoryStoreError(
                    f"Adaptive history '{self._file_path}' contains "
                    "a non-text card ID"
                )
            histories[stored_deck_id] = set(raw_card_ids)
        return histories

    def _write_all(self, histories: Dict[str, Set[str]]) -> None:
        """Write to a sibling temporary file, then replace the target."""
        payload = {
            "version": 1,
            "decks": {
                deck_id: sorted(card_ids)
                for deck_id, card_ids in sorted(histories.items())
            },
        }
        temporary_path = self._file_path.with_name(
            f".{self._file_path.name}.tmp"
        )
        try:
            self._file_path.parent.mkdir(parents=True, exist_ok=True)
            temporary_path.write_text(
                json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            temporary_path.replace(self._file_path)
        except OSError as exc:
            try:
                temporary_path.unlink(missing_ok=True)
            except OSError:
                pass
            raise HistoryStoreError(
                f"Cannot save adaptive history '{self._file_path}': {exc}"
            ) from exc
