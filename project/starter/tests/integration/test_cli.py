"""CLI wiring and user-facing error handling tests."""

import json
import subprocess
import sys
from pathlib import Path
from typing import FrozenSet, Sequence, Tuple

import pytest

import main as cli
from utils.errors import DeckJSONError
from utils.models import Flashcard, QuizResult

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class FakeLoader:
    def __init__(self, cards: Sequence[Flashcard]) -> None:
        self.cards = cards

    def load(self, file_path: str) -> Sequence[Flashcard]:
        return self.cards


class FailingLoader:
    def load(self, file_path: str) -> Sequence[Flashcard]:
        raise DeckJSONError("bad deck JSON")


class FakeHistoryStore:
    def __init__(self, file_path: Path) -> None:
        self.file_path = file_path

    def load(self, deck_id: str) -> FrozenSet[str]:
        return frozenset()

    def record_missed(self, deck_id: str, card_ids: FrozenSet[str]) -> None:
        return None


class FakeUI:
    def __init__(self, show_summary: bool = True) -> None:
        self.show_summary_enabled = show_summary
        self.summary: QuizResult | None = None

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
    assert args.stats is True


def test_main_runs_quiz_with_selected_mode(
    monkeypatch: pytest.MonkeyPatch,
    sample_cards: Tuple[Flashcard, ...],
) -> None:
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
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(cli, "JSONFlashcardDataLoader", FailingLoader)

    exit_code = cli.main(["--file", "data/broken.json"])

    captured = capsys.readouterr()
    assert exit_code == 1
    assert "Error: bad deck JSON" in captured.err
    assert "Traceback" not in captured.err


@pytest.mark.parametrize("exception", [EOFError, KeyboardInterrupt])
def test_main_handles_interrupted_input(
    monkeypatch: pytest.MonkeyPatch,
    sample_cards: Tuple[Flashcard, ...],
    capsys: pytest.CaptureFixture[str],
    exception: type[BaseException],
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


def test_help_shows_all_supported_arguments() -> None:
    """The subprocess help output documents each primary CLI option."""
    # Arrange
    command = [sys.executable, "main.py", "--help"]

    # Act
    completed = subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        capture_output=True,
        check=False,
        text=True,
        timeout=20,
    )

    # Assert
    assert completed.returncode == 0
    assert "--file" in completed.stdout
    assert "--mode" in completed.stdout
    assert "--history-file" in completed.stdout
    assert "--stats" in completed.stdout


def test_short_flags_run_full_quiz_and_print_summary(tmp_path: Path) -> None:
    """Short file/mode flags should run a complete stdin-driven session."""
    # Arrange
    deck = json.loads(
        (PROJECT_ROOT / "data" / "glossary.json").read_text(encoding="utf-8")
    )
    answers = "\n".join(card["back"] for card in deck) + "\n"
    history_path = tmp_path / "history.json"
    command = [
        sys.executable,
        "main.py",
        "-f",
        "data/glossary.json",
        "-m",
        "sequential",
        "--history-file",
        str(history_path),
        "--stats",
    ]

    # Act
    completed = subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        input=answers,
        capture_output=True,
        check=False,
        text=True,
        timeout=20,
    )

    # Assert
    assert completed.returncode == 0
    assert "Total Questions" in completed.stdout
    assert f"{len(deck):>14}" in completed.stdout


def test_missing_deck_exits_one_without_traceback(tmp_path: Path) -> None:
    """A missing deck is reported as an ordinary CLI error."""
    # Arrange
    command = [
        sys.executable,
        "main.py",
        "-f",
        "data/not-here.json",
        "--history-file",
        str(tmp_path / "history.json"),
    ]

    # Act
    completed = subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        capture_output=True,
        check=False,
        text=True,
        timeout=20,
    )

    # Assert
    assert completed.returncode == 1
    assert "Error:" in completed.stderr
    assert "Traceback" not in completed.stderr


def test_invalid_deck_exits_one_without_traceback(
    tmp_path: Path, isolated_app: Path
) -> None:
    """Malformed deck input is reported without a Python traceback."""
    # Arrange
    data_dir = isolated_app / "data"
    (data_dir / "broken.json").write_text("[{bad json]", encoding="utf-8")
    command = [
        sys.executable,
        "main.py",
        "--file",
        "data/broken.json",
        "--history-file",
        str(tmp_path / "history.json"),
    ]

    # Act
    completed = subprocess.run(
        command,
        cwd=isolated_app,
        capture_output=True,
        check=False,
        text=True,
        timeout=20,
    )

    # Assert
    assert completed.returncode == 1
    assert "Error:" in completed.stderr
    assert "Traceback" not in completed.stderr


def test_invalid_mode_uses_argparse_exit_code_two(tmp_path: Path) -> None:
    """An unrecognized mode is rejected by argparse."""
    # Arrange
    command = [
        sys.executable,
        "main.py",
        "--file",
        "data/glossary.json",
        "--mode",
        "unknown",
        "--history-file",
        str(tmp_path / "history.json"),
    ]

    # Act
    completed = subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        capture_output=True,
        check=False,
        text=True,
        timeout=20,
    )

    # Assert
    assert completed.returncode == 2
    assert "invalid choice" in completed.stderr
    assert "Traceback" not in completed.stderr


def test_exit_command_ends_session_gracefully(
    isolated_app: Path, tmp_path: Path
) -> None:
    """Typing exit stops early and still renders the partial summary."""
    # Arrange
    (isolated_app / "data" / "one-card.json").write_text(
        json.dumps([{"front": "Question", "back": "Answer"}]),
        encoding="utf-8",
    )
    command = [
        sys.executable,
        "main.py",
        "--file",
        "data/one-card.json",
        "--mode",
        "sequential",
        "--stats",
        "--history-file",
        str(tmp_path / "history.json"),
    ]

    # Act
    completed = subprocess.run(
        command,
        cwd=isolated_app,
        input="exit\n",
        capture_output=True,
        check=False,
        text=True,
        timeout=20,
    )

    # Assert
    assert completed.returncode == 0
    assert "Quiz Summary" in completed.stdout
    assert "Incorrect." not in completed.stdout
    assert "Traceback" not in completed.stderr


def test_no_stats_flag_hides_summary(
    isolated_app: Path, tmp_path: Path
) -> None:
    """The optional --no-stats switch suppresses the final table."""
    # Arrange
    (isolated_app / "data" / "one-card.json").write_text(
        json.dumps([{"front": "Question", "back": "Answer"}]),
        encoding="utf-8",
    )
    command = [
        sys.executable,
        "main.py",
        "--file",
        "data/one-card.json",
        "--no-stats",
        "--history-file",
        str(tmp_path / "history.json"),
    ]

    # Act
    completed = subprocess.run(
        command,
        cwd=isolated_app,
        input="Answer\n",
        capture_output=True,
        check=False,
        text=True,
        timeout=20,
    )

    # Assert
    assert completed.returncode == 0
    assert "Quiz Summary" not in completed.stdout
