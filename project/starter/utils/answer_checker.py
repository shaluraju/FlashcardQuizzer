"""Case-insensitive answer comparison helpers."""


def answers_match(submitted_answer: str, expected_answer: str) -> bool:
    """Compare answers without regard to letter case or whitespace placement.

    Removing all whitespace lets answers such as ``"hyper text"`` match
    ``"Hypertext"`` while leaving punctuation and spelling significant.
    """
    submitted = "".join(submitted_answer.casefold().split())
    expected = "".join(expected_answer.casefold().split())
    return submitted == expected
