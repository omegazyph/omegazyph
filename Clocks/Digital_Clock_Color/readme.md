# Digital Clock (`main.py`)

A terminal-based digital clock written in Python using a modular, class-based structure (`Imports`, `Color_Codes`, `logo`, `fuctions`, and `Main_Process`). It displays the local date and time in two aligned columns, rotates colors every second using ANSI escape sequences, and automatically rolls over the date at midnight.

---

## Features

* **Class-Based Organization:** Separates imports, ANSI color definitions, startup ASCII branding, helper functions, and main execution into dedicated classes with `@staticmethod` utilities.
* **Localized In-Place Updates:** Uses ANSI cursor positioning (`\033[1A`, `\033[16G`) to refresh only the `time` column every second while keeping the `DATE` header and date value static until the calendar day changes.
* **Automatic Midnight Date Rollover:** Detects when the local date changes (`current_date != active_date`) and updates the date column automatically.
* **Second-by-Second Color Rotation:** Cycles through bold ANSI terminal colors (`RED`, `GREEN`, `YELLOW`, `CYAN`, `MAGENTA`, `BLUE`) based on the current Unix epoch second.
* **Zero External Dependencies:** Built entirely with Python's standard library (`datetime`, `os`, `sys`, `time`) and native ANSI color codes.
* **Clean Exit Handling:** Catches `KeyboardInterrupt` (`Control + C`) to restore the terminal prompt cleanly and display a closing banner.

---

## Requirements

* **Python 3.7+**
* A terminal with ANSI escape code support (e.g., Windows Terminal, Git Bash, Linux terminal, or macOS Terminal).

---

## Usage

1. Save the script as `main.py`.
2. Run the script from your terminal:

```bash
python main.py
```

3.Press `Control + C` at any time to stop the clock cleanly.

---

## Example Output

```text
   DATE          time
2026-11-30     16:18:42
```

---

## Script Structure

| Class | Purpose |
| :--- | :--- |
| `Imports` | Groups standard library imports (`datetime`, `timezone`, `os`, `sys`, `time`). |
| `Color_Codes` | Defines reusable ANSI escape codes for bold and colored terminal output. |
| `logo` | Stores and prints the startup `OMEGAZYPH` ASCII art banner. |
| `fuctions` | Provides color typing output, centered ASCII banners, status messages, and `run_clock()`. |
| `Main_Process` | Clears the terminal, displays startup branding, launches `run_clock()`, and prints the closing banner. |

---

## Author

* **omegazyph**
* Date:         2026-08-17
* Script Name:  main.py
* Updated:      2026-11-30
* Description:  Displays a live digital clock in the terminal that rotates colors every second until interrupted with Control + C.
