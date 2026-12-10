# Number Guesser Terminal Game (Omegazyph Edition)

## Overview

`number_guesser.py` is an interactive, multi-player terminal-based number guessing game styled in the `omegazyph` command-line format. Players enter guesses within a configurable numeric range to match a randomly generated secret number, receive round-by-round high/low feedback, and track cumulative wins across sessions.

## Features

* **Multi-Player Support**: Add one or more comma-separated players at setup so everyone can submit guesses in each round.
* **Customizable Number Range**: Play with the classic `1` to `10` range or set a custom maximum secret number (`2` or higher).
* **Round Feedback & Winner Detection**: Displays whether each player's guess was too low, too high, or an exact match, and identifies either the exact winner(s) or the closest guess when no one hits the target.
* **Persistent Scoreboard**: Saves and increments player win totals in `number_guesser_scores.json` in the script directory so wins carry over across sessions.
* **Omegazyph Terminal Styling & Validation**: Features centered ASCII section banners, ANSI color-coded status messages, typewriter output, input range validation, and clean `KeyboardInterrupt` (`Ctrl+C`) exit handling.

## How to Play

1. **Game Setup**: Review the saved scoreboard (if previous wins exist), enter comma-separated player names, and choose the maximum secret number (or press Enter for `10`).
2. **Submit Guesses**: Each player enters a whole-number guess within the active range (`1` to the chosen maximum).
3. **Round Results**: The script evaluates every guess, reveals the secret number, announces exact winner(s) or the closest player(s), and updates `number_guesser_scores.json` for exact matches.
4. **Play Again**: Choose whether to play another round with a freshly generated secret number or exit and view the updated scoreboard.

## Project Structure

```text
number_guesser/
|-- number_guesser.py
|-- number_guesser_scores.json
|-- README.md
```

## Getting Started

1. Ensure Python 3 is installed on your system.
2. Place `number_guesser.py` in your project directory.
3. Run the game from your terminal:

```bash
python number_guesser.py
```

## Credits

* Created by **omegazyph** (originally written `2024-04-15`, updated `2026-12-10`).
