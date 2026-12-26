"""Build quiz summaries from recorded attempts."""

from typing import Iterable

from .models import QuizAttempt, QuizResult


def summarize_attempts(attempts: Iterable[QuizAttempt]) -> QuizResult:
    """Return an immutable summary record for a sequence of quiz attempts."""
    return QuizResult(attempts=tuple(attempts))
