"""Tests for answer normalization and comparison."""

import pytest

from utils.answer_checker import answers_match


def test_answers_match_ignores_case_and_all_whitespace() -> None:
    assert answers_match(
        "hyper text transfer protocol", "Hypertext Transfer Protocol"
    )
    assert answers_match("  domain\tname\nsystem ", "Domain Name System")


def test_answers_match_keeps_spelling_and_punctuation_significant() -> None:
    assert not answers_match(
        "Hypertext Transfer Protocols", "Hypertext Transfer Protocol"
    )
    assert not answers_match("well-known", "well known")


def test_two_empty_answers_match() -> None:
    assert answers_match(" \t\n", "")


@pytest.mark.parametrize(
    ("submitted", "expected", "matches"),
    [
        ("ß", "ss", True),
        ("domain\tname\nsystem", "Domain Name System", True),
        ("", "answer", False),
    ],
)
def test_answer_matching_handles_unicode_whitespace_and_empty_values(
    submitted: str, expected: str, matches: bool
) -> None:
    """Casefold and whitespace rules apply consistently to edge values."""
    # Arrange

    # Act
    result = answers_match(submitted, expected)

    # Assert
    assert result is matches
