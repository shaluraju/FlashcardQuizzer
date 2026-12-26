"""Console input/output for interactive quiz sessions."""

import sys
import unicodedata
from typing import Callable, Optional, Protocol

from .models import QuizResult


class QuizUI(Protocol):
    """Small input/output boundary required by the quiz engine."""

    def ask_for_answer(self, front: str) -> str:
        """Display a card front and return the learner's answer."""
        ...

    def show_feedback(self, correct: bool, expected_answer: str) -> None:
        """Display immediate answer feedback."""
        ...

    def show_summary(self, result: QuizResult) -> None:
        """Display the final session summary."""
        ...


class ConsoleUI:
    """Render prompts and summaries through injectable console functions."""

    def __init__(
        self,
        read_line: Callable[[str], str] = input,
        write_line: Callable[[str], None] = print,
        use_color: Optional[bool] = None,
        show_summary: bool = True,
    ) -> None:
        """Create a console UI with injectable I/O and optional ANSI colors.

        When ``use_color`` is omitted, colors are enabled only when standard
        output is an interactive terminal.
        """
        self._read_line = read_line
        self._write_line = write_line
        self._use_color = (
            sys.stdout.isatty() if use_color is None else use_color
        )
        self._show_summary = show_summary

    def ask_for_answer(self, front: str) -> str:
        """Display a card front and return the learner's answer text."""
        return self._read_line(f"\n{self._safe_text(front)}\nYour answer: ")

    def show_feedback(self, correct: bool, expected_answer: str) -> None:
        """Display immediate correct/incorrect feedback."""
        if correct:
            self._write_line(self._colorize("Correct!", "\033[32m"))
        else:
            self._write_line(self._colorize("Incorrect.", "\033[31m"))
            self._write_line(
                f"Correct answer: {self._safe_text(expected_answer)}"
            )

    def show_summary(self, result: QuizResult) -> None:
        """Display totals, accuracy percentage, and missed card fronts."""
        if not self._show_summary:
            return
        self._write_line("\nQuiz Summary")
        self._write_line("+------------------+----------------+")
        self._write_line(
            f"| {'Total Questions':<16} | {result.total_questions:>14} |"
        )
        self._write_line(
            f"| {'Accuracy':<16} | {result.accuracy_percent:>13.1f}% |"
        )
        self._write_line("+------------------+----------------+")
        self._write_line("Missed terms:")
        if result.missed_terms:
            for term in result.missed_terms:
                self._write_line(f"- {self._safe_text(term)}")
        else:
            self._write_line("- None")

    @staticmethod
    def _safe_text(value: str) -> str:
        """Escape controls so deck text cannot alter terminal output."""
        pieces: list[str] = []
        for character in value:
            if unicodedata.category(character) == "Cc":
                pieces.append(
                    character.encode("unicode_escape").decode("ascii")
                )
            else:
                pieces.append(character)
        return "".join(pieces)

    def _colorize(self, value: str, color_code: str) -> str:
        """Wrap feedback in ANSI color when console color is enabled."""
        if not self._use_color:
            return value
        return f"{color_code}{value}\033[0m"
