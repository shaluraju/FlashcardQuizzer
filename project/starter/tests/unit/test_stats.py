"""Tests for quiz result totals and missed-term summaries."""

import pytest

from utils.models import QuizAttempt, QuizResult
from utils.stats import summarize_attempts


def test_summary_counts_questions_accuracy_and_unique_misses() -> None:
    attempts = (
        QuizAttempt("a", "HTTP", "Hypertext", "wrong", False),
        QuizAttempt(
            "b", "DNS", "Domain Name System", "domain name system", True
        ),
        QuizAttempt("a", "HTTP", "Hypertext", "still wrong", False),
    )

    result = summarize_attempts(attempts)

    assert result.total_questions == 3
    assert result.correct_answers == 1
    assert result.accuracy_percent == pytest.approx(100 / 3)
    assert result.missed_terms == ("HTTP",)


def test_empty_summary_has_zero_accuracy() -> None:
    result = QuizResult(attempts=())

    assert result.total_questions == 0
    assert result.accuracy_percent == 0.0
    assert result.missed_terms == ()
