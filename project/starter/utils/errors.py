"""Expected application errors, suitable for friendly CLI messages."""


class FlashcardQuizError(Exception):
    """Base class for errors the CLI can report without a traceback."""


class DeckFileNotFoundError(FlashcardQuizError, FileNotFoundError):
    """Raised when the requested deck path does not exist or is not a file."""


class DeckJSONError(FlashcardQuizError, ValueError):
    """Raised when the deck file is not valid JSON."""


class DeckValidationError(FlashcardQuizError, ValueError):
    """Raised when JSON does not match the supported deck schema."""


class HistoryStoreError(FlashcardQuizError):
    """Raised when missed-card history cannot be read or written safely."""


class StrategyError(FlashcardQuizError):
    """Raised when a selection strategy cannot honor its selection contract."""


class UnsupportedModeError(StrategyError):
    """Raised when a quiz mode name has no registered strategy."""
