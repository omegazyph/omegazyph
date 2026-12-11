# Tic Tac Toe (`Tic_Tac_Toe.py`)

## Overview

`Tic_Tac_Toe.py` is a command-line two-player Tic Tac Toe game styled in the **omegazyph** terminal suite aesthetic. It supports customizable square grid dimensions (`3x3` or larger), coordinate validation, colored ASCII grid rendering, and full win/tie detection across rows, columns, and both diagonals.

## Features

* **Customizable Board Sizes**: Play on a classic `3x3` board or scale up to larger square grids (`4x4`, `5x5`, and beyond).
* **Omegazyph Terminal UI**: Opens with the framed `OMEGAZYPH` ASCII art banner, RGB ANSI color palette (magenta, cyan, neon green, and gold), typewriter status messages, and a matchup summary screen.
* **Formatted Coordinate Grid**: Displays row and column indices around a bordered board with cyan `X` markers for Player 1, magenta `O` markers for Player 2, and dimmed `.` placeholders for open spaces.
* **Complete Win & Tie Detection**: Automatically checks horizontal rows, vertical columns, the main diagonal, and the anti-diagonal after every move, and detects full-board ties.
* **Robust Input & Exit Handling**: Validates board sizes and move coordinates to prevent out-of-bounds or non-numeric crashes, supports multi-match replay loops, and exits cleanly on `Ctrl+C` (`KeyboardInterrupt`).
* **Zero External Dependencies**: Uses only Python's standard library (`itertools`, `os`, `sys`, `time`).

## How to Run

Open a terminal in the project directory and run:

```bash
python3 Tic_Tac_Toe.py
```

## Project Structure

```text
Tic_Tac_Toe/
|-- Tic_Tac_Toe.py
|-- README.md
```

## Gameplay Walkthrough

1. Launch `Tic_Tac_Toe.py` to view the startup banner and player marker assignments (`Player 1 = X`, `Player 2 = O`).
2. Enter your desired square board size (`3` or higher).
3. On each turn, enter the target **column** coordinate (`0` to `size - 1`) followed by the **row** coordinate (`0` to `size - 1`).
4. Play until one player completes a full horizontal, vertical, or diagonal line—or the board fills for a tie—then enter `y` to start a new match or `n` to exit.

## Credits

* Created by **omegazyph**.
