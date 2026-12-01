# OMEGAZYPH SHA-256 Generator (`SHA256_generator.py`)

A terminal-based Python utility that prompts for a password, computes its SHA-256 digest, displays the result, and optionally saves the hash to `inputhash.txt` right next to the script.

## How It Works

* **SHA-256 Digest Generation:** Takes the entered password, appends a trailing newline (`\n`) to match standard line-based hashing behavior, encodes it as UTF-8, and computes the lowercase hexadecimal SHA-256 digest using `hashlib`.
* **Script-Anchored Output:** Resolves the script's own directory using `Imports.Path(__file__).resolve().parent` so `inputhash.txt` is written next to `SHA256_generator.py` regardless of your current working directory.
* **Interactive Terminal UI:** Uses custom ANSI color codes, a typing-effect helper, centered ASCII banners, and status prefixes (`[*]`, `[+]`, `[!]`, `[X]`, `[~]`), with clean `KeyboardInterrupt` and `OSError` handling.

## File Structure

```text
hash-tools/
├── SHA256_generator.py
├── SHA256_generator_README.md
└── inputhash.txt
```

## Requirements

* Python 3.x (standard library only: `hashlib`, `os`, `pathlib`, `sys`, `time`)

## Usage

Run the script from your terminal:

```text
python SHA256_generator.py
```

When prompted:

1. Enter the password you want to hash.
2. Review the generated SHA-256 digest displayed on screen.
3. Enter `y` to save the hash to `inputhash.txt` next to the script, or `n` to leave it unsaved.

## Responsible Use Notice

Use this utility only on systems, accounts, or test data that you own or have explicit authorization to test.
