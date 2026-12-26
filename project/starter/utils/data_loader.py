"""Interfaces for loading and validating JSON flashcard decks."""

from abc import ABC, abstractmethod
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Sequence, Union

from .errors import DeckFileNotFoundError, DeckJSONError, DeckValidationError
from .models import Flashcard

DeckPath = Union[str, Path]
DECK_BASE_DIR = Path(__file__).parent.parent / "data"
MAX_DECK_FILE_SIZE_MB = 10
MAX_CARDS_PER_DECK = 10_000


class FlashcardDataLoader(ABC):
    """Load a deck from storage and return normalized flashcards.

    Implementations own file-format concerns and must not print or prompt.
    Returned cards must have stable, unique IDs and non-empty front/back text.
    A loader should reject an empty deck unless the application explicitly
    chooses to support it.
    """

    @abstractmethod
    def load(self, file_path: DeckPath) -> Sequence[Flashcard]:
        """Read, parse, and validate one flashcard deck.

        Args:
            file_path: Relative path to a JSON deck inside the application's
                ``data/`` directory. The concrete implementation also accepts
                paths prefixed with ``data/`` for the starter CLI examples.

        Returns:
            An immutable or read-only sequence of validated ``Flashcard``
            objects in source order.

        Raises:
            DeckFileNotFoundError: The path does not identify a readable file.
            DeckJSONError: The file contents are not valid JSON or cannot be
                decoded as text.
            DeckValidationError: The JSON root or any card does not match the
                supported schema, has missing fields, or has blank text.
        """
        raise NotImplementedError


class JSONFlashcardDataLoader(FlashcardDataLoader):
    """Load list or ``{"cards": [...]}`` JSON decks into flashcards.

    Both complete key pairs, ``Front``/``Back`` and ``front``/``back``, are
    accepted so the starter decks remain usable. Deck paths are confined to
    ``data/``. Card IDs use normalized card content, so reordering a deck does
    not invalidate adaptive history.
    """

    def load(self, file_path: DeckPath) -> Sequence[Flashcard]:
        """Read a JSON deck and raise the documented deck errors."""
        requested_path = Path(file_path)
        if requested_path.is_absolute():
            raise DeckFileNotFoundError(
                "Flashcard path must be relative to the application's "
                "data directory"
            )
        if requested_path.parts and requested_path.parts[0] == "data":
            requested_path = Path(*requested_path.parts[1:])

        base_dir = DECK_BASE_DIR.resolve()
        path = (base_dir / requested_path).resolve()
        if not path.is_relative_to(base_dir):
            raise DeckFileNotFoundError(
                "Flashcard path escapes the data directory"
            )

        try:
            file_size = path.stat().st_size
            if file_size > MAX_DECK_FILE_SIZE_MB * 1024 * 1024:
                raise DeckValidationError(
                    f"Flashcard file exceeds the {MAX_DECK_FILE_SIZE_MB} MB "
                    "size limit"
                )
            raw_text = path.read_text(encoding="utf-8")
        except DeckValidationError:
            raise
        except OSError as exc:
            raise DeckFileNotFoundError(
                f"Cannot read flashcard file '{path}': {exc.strerror or exc}"
            ) from exc
        except UnicodeError as exc:
            raise DeckJSONError(
                f"Flashcard file '{path}' is not valid UTF-8 text"
            ) from exc

        try:
            payload: Any = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            raise DeckJSONError(
                f"Flashcard file '{path}' contains malformed JSON at line "
                f"{exc.lineno}, column {exc.colno}"
            ) from exc

        if isinstance(payload, dict):
            if "cards" not in payload:
                raise DeckValidationError(
                    "Deck object must contain a 'cards' list"
                )
            card_data: Any = payload["cards"]
        else:
            card_data = payload

        if not isinstance(card_data, list):
            raise DeckValidationError(
                "Deck must be a list of cards or an object with a 'cards' list"
            )
        if not card_data:
            raise DeckValidationError(
                "Deck must contain at least one flashcard"
            )
        if len(card_data) > MAX_CARDS_PER_DECK:
            raise DeckValidationError(
                f"Deck exceeds the maximum of {MAX_CARDS_PER_DECK:,} "
                "flashcards"
            )

        cards: List[Flashcard] = []
        content_occurrences: Dict[str, int] = {}
        for index, item in enumerate(card_data, start=1):
            if not isinstance(item, dict):
                raise DeckValidationError(
                    f"Card {index} must be a JSON object"
                )
            front, back = self._read_card_fields(item, index)
            canonical_content = json.dumps(
                [front, back], ensure_ascii=False, separators=(",", ":")
            )
            card_hash = hashlib.sha256(
                canonical_content.encode("utf-8")
            ).hexdigest()[:16]
            occurrence = content_occurrences.get(card_hash, 0) + 1
            content_occurrences[card_hash] = occurrence
            card_id = (
                card_hash if occurrence == 1 else f"{card_hash}:{occurrence}"
            )
            cards.append(
                Flashcard(
                    card_id=card_id,
                    front=front,
                    back=back,
                )
            )
        return tuple(cards)

    @staticmethod
    def _read_card_fields(item: Dict[str, Any], index: int) -> tuple[str, str]:
        """Read one supported key pair and validate its text values."""
        if "Front" in item and "Back" in item:
            front_value, back_value = item["Front"], item["Back"]
        elif "front" in item and "back" in item:
            front_value, back_value = item["front"], item["back"]
        else:
            raise DeckValidationError(
                f"Card {index} must contain either 'Front' and 'Back' or "
                "'front' and 'back'"
            )

        if not isinstance(front_value, str) or not front_value.strip():
            raise DeckValidationError(
                f"Card {index} has a blank or non-text front"
            )
        if not isinstance(back_value, str) or not back_value.strip():
            raise DeckValidationError(
                f"Card {index} has a blank or non-text back"
            )
        return front_value.strip(), back_value.strip()
