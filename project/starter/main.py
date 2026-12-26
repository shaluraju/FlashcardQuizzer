"""Command-line entry point for the Flashcard Quizzer."""

import argparse
import hashlib
import sys
from pathlib import Path
from typing import Optional, Sequence

from utils.data_loader import JSONFlashcardDataLoader
from utils.errors import FlashcardQuizError
from utils.history_store import MissedTermsStore
from utils.quiz_engine import QuizEngine
from utils.strategy_factory import StrategyFactory
from utils.ui import ConsoleUI


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser for one interactive quiz session."""
    parser = argparse.ArgumentParser(
        description="Load a JSON flashcard deck and quiz yourself."
    )
    parser.add_argument(
        "--file",
        "-f",
        required=True,
        help=(
            "Path to a JSON deck (a list of cards or an object with "
            "a cards list)"
        ),
    )
    parser.add_argument(
        "--mode",
        "-m",
        choices=("sequential", "random", "adaptive"),
        default="sequential",
        help="Card selection mode (default: sequential)",
    )
    parser.add_argument(
        "--history-file",
        type=Path,
        default=Path(__file__).resolve().parent / "missed_terms.json",
        help="Path for adaptive missed-card history",
    )
    parser.add_argument(
        "--stats",
        action=argparse.BooleanOptionalAction,
        default=True,
        help=(
            "Show final statistics (enabled by default; use --no-stats to "
            "hide)"
        ),
    )
    return parser


def _deck_id(file_path: str) -> str:
    """Create a stable, non-path-revealing identifier for one deck location."""
    requested_path = Path(file_path)
    if requested_path.is_absolute():
        resolved_path = requested_path.resolve()
    else:
        if requested_path.parts and requested_path.parts[0] == "data":
            requested_path = Path(*requested_path.parts[1:])
        data_dir = Path(__file__).resolve().parent / "data"
        resolved_path = (data_dir / requested_path).resolve()
    return hashlib.sha256(str(resolved_path).encode("utf-8")).hexdigest()[:16]


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Run a quiz and return an exit code without exposing tracebacks."""
    parser = build_parser()
    arguments = parser.parse_args(argv)
    loader = JSONFlashcardDataLoader()
    ui = ConsoleUI(show_summary=arguments.stats)

    try:
        cards = loader.load(arguments.file)
        strategy = StrategyFactory().create(arguments.mode)
        history_store = MissedTermsStore(arguments.history_file)
        engine = QuizEngine(strategy, ui, history_store)
        engine.run(cards, _deck_id(arguments.file))
    except FlashcardQuizError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except EOFError:
        print("\nInput ended before the quiz was complete.", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nQuiz interrupted.", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
