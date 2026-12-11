# PasswordGen (`PasswordGen.py`)

## Overview

`PasswordGen.py` is a command-line password and cryptographic hexadecimal token generator built in the **omegazyph** terminal suite style. It uses Python's cryptographically secure `secrets` module (rather than `random`) to generate strong passwords with customizable lengths and optional character repetition, alongside a 16-byte hexadecimal token.

## Features

* **Cryptographically Secure Entropy**: Uses `secrets.choice()` and `secrets.token_hex(16)` backed by the operating system's secure randomness source (`os.urandom`), avoiding the predictable seed weaknesses of Python's `random` module.
* **Two Password Generation Modes**:
  1. **Unique Characters Only (`1`)**: Selects characters without replacement so no character repeats within the generated password (up to the full 94-character pool size).
  2. **Repetition Allowed (`2`)**: Selects each character independently from uppercase letters, lowercase letters, digits, and punctuation for full cryptographic entropy at any length.
* **Instant 16-Byte Hex Token**: Outputs a 32-character hexadecimal token (`0-9`, `a-f`) alongside every generated password for use as API keys, session identifiers, or symbol-free secrets.
* **Omegazyph Terminal UI**: Features the custom `OMEGAZYPH` ASCII art banner, RGB ANSI color styling, typewriter status output, interactive regeneration loop, and clean `Ctrl+C` (`KeyboardInterrupt`) handling.
* **Zero External Dependencies**: Uses only Python's standard library (`os`, `secrets`, `string`, `sys`, `time`).

## How to Run

Open a terminal in the project directory and run:

```bash
python3 PasswordGen.py
```

## Project Structure

```text
Password_Generator/
|-- PasswordGen.py
|-- README.md
```

## Usage Walkthrough

1. Launch `PasswordGen.py` in your terminal.
2. Enter your desired password length (any whole number greater than or equal to `1`).
3. Choose whether to prevent character repetition (`1`) or allow character repetition (`2`).
4. Copy your generated password and/or 16-byte hex token from the framed output block, then enter `y` to generate another set or `n` to exit.

## Credits

* Created by **omegazyph**.
