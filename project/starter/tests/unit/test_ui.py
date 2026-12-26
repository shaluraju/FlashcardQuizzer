"""Tests for console prompt and feedback output."""

from utils.models import QuizAttempt, QuizResult
from utils.ui import ConsoleUI


def test_prompt_displays_card_front_and_returns_answer() -> None:
    prompts = []
    ui = ConsoleUI(
        read_line=lambda prompt: prompts.append(prompt) or "answer",
        write_line=lambda _: None,
    )

    assert ui.ask_for_answer("Question") == "answer"
    assert "Question" in prompts[0]


def test_correct_feedback_is_green_when_color_enabled() -> None:
    output = []
    ui = ConsoleUI(write_line=output.append, use_color=True)

    ui.show_feedback(True, "Expected")

    assert output == ["\033[32mCorrect!\033[0m"]


def test_incorrect_feedback_is_red_and_answer_is_next_line() -> None:
    output = []
    ui = ConsoleUI(write_line=output.append, use_color=True)

    ui.show_feedback(False, "Expected Answer")

    assert output == [
        "\033[31mIncorrect.\033[0m",
        "Correct answer: Expected Answer",
    ]


def test_feedback_has_no_color_when_disabled() -> None:
    output = []
    ui = ConsoleUI(write_line=output.append, use_color=False)

    ui.show_feedback(True, "Expected")

    assert output == ["Correct!"]


def test_summary_shows_totals_and_missed_term() -> None:
    output = []
    result = QuizResult(
        (QuizAttempt("a", "HTTP", "Hypertext", "wrong", False),)
    )
    ui = ConsoleUI(write_line=output.append, use_color=False)

    ui.show_summary(result)

    rendered = "\n".join(output)
    assert "Total Questions" in rendered
    assert "100.0%" not in rendered
    assert "0.0%" in rendered
    assert "- HTTP" in rendered


def test_card_text_control_characters_are_escaped() -> None:
    output = []
    ui = ConsoleUI(
        read_line=lambda prompt: output.append(prompt) or "answer",
        write_line=output.append,
    )

    ui.ask_for_answer("Question\x1b[31m")

    assert "\\x1b" in output[0]
