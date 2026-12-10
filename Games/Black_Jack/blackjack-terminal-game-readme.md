# Blackjack Terminal Game (Omegazyph Edition)

## Overview

`Black_Jack.py` is an interactive terminal-based Blackjack game styled in the `omegazyph` command-line format. Play multi-round hands against the dealer with ASCII card rendering, betting, input validation, and automatic balance persistence across sessions.

## Features

* **Multi-Round Gameplay**: Play continuous rounds against the dealer with automatic 52-card deck replenishment when cards run low.
* **Persistent Multi-Player Balances**: Player balances and baseline deposits are saved automatically to `blackjack_balances.json` in the script directory so winnings carry over when leaving and returning.
* **Returning Player Detection**: Entering an existing player name detects the saved record and lets the player continue with their saved balance or start a fresh bankroll.
* **Betting & Payouts**: Place bets up to your current balance, with natural Blackjack payouts (`2.5x`), standard wins (`2x`), pushes (bet returned), and bust handling.
* **ASCII Card Art & Terminal Styling**: Side-by-side ASCII cards (with the dealer's second card hidden until the dealer's turn), ANSI color-coded status messages, centered section banners, and typewriter output.
* **Input Validation & Safe Exit**: Guards against empty names, non-numeric values, out-of-range bets, and `KeyboardInterrupt` (`Ctrl+C`) exits while saving the active player's balance.

## How to Play

1. **Table Setup**: Enter your player name and starting balance (or choose whether to continue with a previously saved balance).
2. **Place Your Bet**: Enter a whole-number bet up to your current balance.
3. **Player Turn**:
   * **Hit (`h` / `hit`)**: Draw another card from the deck.
   * **Stand (`s` / `stand`)**: End your turn and keep your current hand total.
   * Hands reaching `21` stand automatically, and totals over `21` bust immediately.
4. **Dealer Turn**: The dealer reveals their hidden card and draws until reaching `17` or higher.
5. **Settlement**: Higher total without busting wins; ties push and return the original bet; balances are saved after round updates and on exit.

## Project Structure

```text
blackjack_game/
|-- Black_Jack.py
|-- blackjack_balances.json
|-- Readme.md
```

## Getting Started

1. Ensure Python 3 is installed on your system.
2. Place `Black_Jack.py` in your project folder.
3. Run the game from your terminal:

```bash
python Black_Jack.py
```

## Credits

* Developed by **omegazyph**.
