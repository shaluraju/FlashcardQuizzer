"""Tests for console prompt, feedback, and summary output."""

from typing import List

from utils.models import QuizAttempt, QuizResult
from utils.ui import ConsoleUI


def test_prompt_displays_card_front_and_returns_answer() -> None:
    # Arrange
    prompts: List[str] = []

    def read_line(prompt: str) -> str:
        prompts.append(prompt)
        return "answer"

    ui = ConsoleUI(read_line=read_line, write_line=lambda _: None)

    # Act
    answer = ui.ask_for_answer("Question")

    # Assert
    assert answer == "answer"
    assert "Question" in prompts[0]


def test_correct_feedback_is_green_when_color_enabled() -> None:
    # Arrange
    output: List[str] = []
    ui = ConsoleUI(write_line=output.append, use_color=True)

    # Act
    ui.show_feedback(True, "Expected")

    # Assert
    assert output == ["\033[32mCorrect!\033[0m"]


def test_incorrect_feedback_is_red_and_answer_is_next_line() -> None:
    # Arrange
    output: List[str] = []
    ui = ConsoleUI(write_line=output.append, use_color=True)

    # Act
    ui.show_feedback(False, "Expected Answer")

    # Assert
    assert output == [
        "\033[31mIncorrect.\033[0m",
        "Correct answer: Expected Answer",
    ]


def test_feedback_has_no_color_when_disabled() -> None:
    # Arrange
    output: List[str] = []
    ui = ConsoleUI(write_line=output.append, use_color=False)

    # Act
    ui.show_feedback(True, "Expected")

    # Assert
    assert output == ["Correct!"]


def test_summary_shows_several_missed_terms_in_order() -> None:
    # Arrange
    output: List[str] = []
    attempts = (
        QuizAttempt("a", "HTTP", "Hypertext", "wrong", False),
        QuizAttempt("b", "DNS", "Domain Name System", "wrong", False),
        QuizAttempt("c", "CPU", "Central Processing Unit", "cpu", True),
    )
    ui = ConsoleUI(write_line=output.append, use_color=False)

    # Act
    ui.show_summary(QuizResult(attempts))

    # Assert
    rendered = "\n".join(output)
    assert "Total Questions" in rendered
    assert "3" in rendered
    assert rendered.index("- HTTP") < rendered.index("- DNS")


def test_single_question_summary_reports_accuracy_and_missed_term() -> None:
    # Arrange
    output: List[str] = []
    attempt = QuizAttempt("a", "HTTP", "Hypertext", "wrong", False)
    ui = ConsoleUI(write_line=output.append, use_color=False)

    # Act
    ui.show_summary(QuizResult((attempt,)))

    # Assert
    rendered = "\n".join(output)
    assert "Total Questions" in rendered
    assert "0.0%" in rendered
    assert "- HTTP" in rendered


def test_control_characters_in_missed_terms_are_escaped() -> None:
    # Arrange
    output: List[str] = []
    attempt = QuizAttempt("a", "HTTP\x1b[2J", "answer", "wrong", False)
    ui = ConsoleUI(write_line=output.append, use_color=False)

    # Act
    ui.show_summary(QuizResult((attempt,)))

    # Assert
    assert "- HTTP\\x1b[2J" in output
