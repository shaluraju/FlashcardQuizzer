"""Interfaces for loading and validating JSON flashcard decks."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Sequence, Union

from .models import Flashcard

DeckPath = Union[str, Path]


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
            file_path: Path to the JSON deck. Relative paths are resolved from
                the current working directory by the concrete implementation.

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
