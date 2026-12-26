# AI-Assisted Development Project Report

**Student Name:** [Your Name]  
**Project Title:** FlashcardQuizzer  
**Date:** [Submission Date]

## Executive Summary

I built FlashcardQuizzer as a Python command-line app for practicing flashcards
from JSON files. A learner can choose sequential, random, or adaptive mode,
answer each card in the terminal, and see immediate feedback followed by a
summary of question count, accuracy, and missed terms. Adaptive mode keeps
missed card IDs in a local JSON file so the next session can prioritize them.

I used AI to plan the module boundaries and create the first implementation,
then steered it when the result did not match the requirements I had in mind.
For example, I called out path traversal and unbounded deck size, tried the
quiz and found that an extra space inside an answer was marked wrong, and
asked for clearer color-coded feedback. The current suite has 58 passing tests
and 97% coverage. Black and flake8 also pass at the project's 79-character
style limit.

## Project Overview

### Problem Statement

I wanted a simple way to practice terms and definitions from a file without
needing a separate study service or graphical app. A plain list of flashcards
is easy to make, but it does not automatically quiz the learner, track missed
terms, or vary the order between sessions.

### Solution Approach

The app is written for Python 3.10+ and uses the standard library at runtime.
It reads either a JSON array of cards or an object containing a `cards` array.
Cards can use the starter decks' lowercase `front`/`back` keys or the
`Front`/`Back` keys from the specification. The loader validates the deck,
limits files to 10 MB and decks to 10,000 cards, and rejects paths that escape
the application's `data/` directory.

I kept the program in separate modules for loading, models, answer checking,
selection strategies, history, the quiz engine, statistics, and terminal I/O.
The three quiz modes implement a shared `SelectionStrategy` interface, while a
factory maps the CLI mode to the chosen strategy. The engine coordinates the
session through small UI and history interfaces, which lets tests use fake
input and storage rather than a real terminal or persistent file.

### Final Features

- [x] Load and validate JSON flashcard decks, with helpful errors and no
  application traceback for expected input failures
- [x] Select cards sequentially or randomly, or prioritize cards missed in
  previous sessions with adaptive mode
- [x] Compare answers without regard to case or whitespace
- [x] Show green correct feedback and red incorrect feedback in an interactive
  terminal; display the correct answer on a separate line after a miss
- [x] Show total questions, accuracy percentage, and missed terms at the end
- [x] Persist adaptive history locally and save updates with atomic replacement
- [x] Check path containment, file size, and card-count limits when loading
  user-selected decks
- [x] Cover the implementation with pytest tests; the current run reports 58
  passed and 97% coverage

<!-- Next section: AI Collaboration Experience -->
