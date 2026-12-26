"""Tests for answer normalization and comparison."""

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
