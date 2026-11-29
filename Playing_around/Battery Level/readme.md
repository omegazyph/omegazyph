# Battery Level Checker 🔋

**Author:** omegazyph  
**Date:** May 1, 2024  
**Updated:** November 28, 2026  
**Version:** v1.1.0  
**Platform:** Cross-Platform (Python 3.x)  

## 📖 Description

`Battery_Level.py` is an interactive Python CLI utility that evaluates a user-entered battery percentage (`0–100`) against an ordered tier lookup table and displays a color-coded status message. It features custom `OMEGAZYPH` ASCII branding, typewriter-style ANSI terminal output, and input validation for out-of-range or non-integer entries.

## 🚀 Key Features

* **Ordered Tier Lookup:** Evaluates battery levels across 7 defined thresholds (`0–5%`, `6–15%`, `16–25%`, `26–45%`, `46–60%`, `61–80%`, and `81–100%`) to deliver clear charging recommendations.
* **Custom CLI Branding & Typewriter Output:** Renders the `OMEGAZYPH` ASCII logo, dynamically centered section banners, and character-by-character ANSI colored messages (`[X]`, `[!]`, `[~]`, `[+]`, `[*]`).
* **Input Validation & Error Handling:** Rejects values outside `0–100` and catches non-integer inputs (`ValueError`) with clear error feedback.
* **Cross-Platform Screen Clearing:** Automatically clears the terminal on both Windows (`cls`) and Unix-like systems (`clear`) on startup.

## 🛠️ Requirements

* **Python:** Python 3.x (uses standard library modules only: `os`, `sys`, `time`)
* **Terminal:** Any terminal emulator supporting ANSI escape color sequences (Windows Terminal, PowerShell, Linux/macOS terminals)

## ▶️ How to Run

1. Ensure Python 3.x is installed on your system.
2. Open a terminal or command prompt and navigate to the project directory:

   ```bash
   cd path/to/your/project
   ```

3. Run `Battery_Level.py`:

   ```bash
   python Battery_Level.py
   ```

   *(On Linux/macOS, you can also make it executable with `chmod +x Battery_Level.py` and run `./Battery_Level.py`.)*

## 💻 Example Output

```text
   ___  __  __ _____ ____    _   ______     ______  _   _
  / _ \|  \/  | ____/ ___|  / \  |__  /\ \ / /  _ \| | | |
 | | | | |\/| |  _|| |  _  / _ \   / /  \ V /| |_) | |_| |
 | |_| | |  | | |__| |_| |/ ___ \ / /_   | | |  __/|  _  |
  \___/|_|  |_|_____\____/_/   \_/____|  |_| |_|   |_| |_|
                        OMEGAZYPH
=================================================================
                          Battery Level
=================================================================
Enter the percentage of the battery (0-100):
>> 70
[+] 70% - Your battery is great. Use it!
=================================================================
                  Thanks for using this program
=================================================================
```

## 📁 Project Structure

```text
Battery_Level/
├── Battery_Level.py   # Main Python battery tier lookup CLI script
└── ReadMe.md          # Project documentation
```

## 📅 Development History

* **v1.1.0 (2026-11-28):** Refactored conditional checks into an ordered tier lookup loop, added `0–100` range validation and `ValueError` handling, and integrated `OMEGAZYPH` ASCII banner and ANSI typewriter output functions.
* **v1.0.0 (2024-05-01):** Initial release of the battery level checker script.

## 🤝 Contribution

Contributions are welcome! If you find any bugs or have suggestions for improvements, feel free to open an issue or submit a pull request.

## 📄 License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
