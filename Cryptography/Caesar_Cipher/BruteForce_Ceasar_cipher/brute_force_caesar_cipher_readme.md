# OMEGAZYPH Caesar Cipher Brute-Force Tool (`BruteForce_Caesar_Cipher.py`)

A terminal-based Python utility that reads an encrypted message from `BruteForce.txt` in the same directory, tests all Caesar cipher shift keys (`1`–`25`) in both forward (`+`) and backward (`-`) directions while preserving original letter case, and automatically identifies the most likely plaintext using English word matching.

## How It Works

* **Script-Anchored File Lookup:** Uses `Imports.pathlib.Path(__file__).resolve().parent` to locate `BruteForce.txt` in the exact folder where `BruteForce_Caesar_Cipher.py` is saved, avoiding working-directory path issues.

* **Bidirectional Shift Sweep (`+` and `-`):** Tests keys `1` through `25` in both forward (`+`) and backward (`-`) shift directions so you do not need to know ahead of time how the message was shifted.

* **Case Preservation:** Shifts uppercase letters (`A`–`Z`) and lowercase letters (`a`–`z`) independently while keeping spaces, numbers, line breaks, and punctuation unchanged.

* **Automatic English Word Scoring & Fallback:** Scores every candidate decryption against a built-in tuple of common English words (`COMMON_ENGLISH_WORDS`) and displays the highest-scoring match automatically. If no common words match (such as a single proper noun or uncommon word), it automatically falls back to displaying all 25 keys in both directions.

* **Interactive Terminal UI:** Features custom ANSI color codes, a typing-effect helper, centered ASCII banners, status prefixes (`[*]`, `[+]`, `[!]`, `[X]`, `[~]`), and graceful handling for `OSError` and `KeyboardInterrupt`.

## File Structure

```bash
Cryptography/
└── Caesar_Cipher/
    └── BruteForce_code/
        ├── BruteForce_Caesar_Cipher.py
        ├── BruteForce_Caesar_Cipher_README.md
        └── BruteForce.txt

```

## Requirements

* Python 3.x (standard library only: `os`, `pathlib`, `re`, `sys`, `time`)

## Usage

Place your encrypted message inside `BruteForce.txt` in the same folder as the script, then run:

```bash
python BruteForce_Caesar_Cipher.py

```

When executed:

1. The script loads the full text from `BruteForce.txt`.

2. It tests all 25 shift keys in both `(+)` and `(-)` directions and displays the top-matching key, shift direction, and decoded message—or lists all 25 keys if no common words are detected.

## Responsible Use Notice

Use this utility only for educational purposes, authorized cryptography exercises, or data you own.
