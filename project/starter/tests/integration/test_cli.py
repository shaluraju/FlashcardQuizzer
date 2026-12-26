"""CLI wiring and user-facing error handling tests."""

from typing import Sequence

import pytest

import main as cli
from utils.errors import DeckJSONError
from utils.models import Flashcard, QuizResult


class FakeLoader:
    def __init__(self, cards: Sequence[Flashcard]) -> None:
        self.cards = cards

    def load(self, file_path: str) -> Sequence[Flashcard]:
        return self.cards


class FailingLoader:
    def load(self, file_path: str) -> Sequence[Flashcard]:
        raise DeckJSONError("bad deck JSON")


class FakeHistoryStore:
    def __init__(self, file_path) -> None:
        self.file_path = file_path

    def load(self, deck_id: str) -> frozenset[str]:
        return frozenset()

    def record_missed(self, deck_id: str, card_ids: frozenset[str]) -> None:
        return None


class FakeUI:
    def __init__(self, read_line=None, write_line=None) -> None:
        self.summary = None

    def ask_for_answer(self, front: str) -> str:
        return "answer"

    def show_feedback(self, correct: bool, expected_answer: str) -> None:
        return None

    def show_summary(self, result: QuizResult) -> None:
        self.summary = result


def test_parser_defaults_to_sequential_and_accepts_history_path() -> None:
    args = cli.build_parser().parse_args(["--file", "data/glossary.json"])

    assert args.mode == "sequential"
    assert args.history_file.name == "missed_terms.json"


def test_main_runs_quiz_with_selected_mode(monkeypatch, sample_cards) -> None:
    monkeypatch.setattr(
        cli, "JSONFlashcardDataLoader", lambda: FakeLoader(sample_cards)
    )
    monkeypatch.setattr(cli, "ConsoleUI", FakeUI)
    monkeypatch.setattr(cli, "MissedTermsStore", FakeHistoryStore)

    exit_code = cli.main(
        ["--file", "data/example.json", "--mode", "sequential"]
    )

    assert exit_code == 0


def test_main_reports_loader_error_without_traceback(
    monkeypatch, capsys
) -> None:
    monkeypatch.setattr(cli, "JSONFlashcardDataLoader", FailingLoader)

    exit_code = cli.main(["--file", "data/broken.json"])

    captured = capsys.readouterr()
    assert exit_code == 1
    assert "Error: bad deck JSON" in captured.err
    assert "Traceback" not in captured.err


@pytest.mark.parametrize("exception", [EOFError, KeyboardInterrupt])
def test_main_handles_interrupted_input(
    monkeypatch, sample_cards, capsys, exception
) -> None:
    class InterruptingUI(FakeUI):
        def ask_for_answer(self, front: str) -> str:
            raise exception()

    monkeypatch.setattr(
        cli, "JSONFlashcardDataLoader", lambda: FakeLoader(sample_cards)
    )
    monkeypatch.setattr(cli, "ConsoleUI", InterruptingUI)
    monkeypatch.setattr(cli, "MissedTermsStore", FakeHistoryStore)

    exit_code = cli.main(["--file", "data/example.json"])

    captured = capsys.readouterr()
    assert exit_code == (130 if exception is KeyboardInterrupt else 1)
    assert "Traceback" not in captured.err
