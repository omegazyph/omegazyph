# OMEGAZYPH SHA-256 Brute Force (`SHA256_brute_force.py`)

A terminal-based Python dictionary utility that loads target SHA-256 digests from `inputhash.txt` and tests candidate words from `password_list.txt` in the same folder as the script.

## How It Works

* **Target Hash Loading:** Reads non-empty, non-comment lines from `inputhash.txt`, extracts the first whitespace-separated token, and normalizes digests to lowercase.
* **Dual-Digest Matching:** For each candidate entry in `password_list.txt`, computes SHA-256 digests for both the newline-terminated line (`clean_word\n`) and the raw string (`clean_word`), then compares them against unmatched target hashes.
* **Script-Anchored Paths:** Uses `Imports.Path(__file__).resolve().parent` to locate `inputhash.txt` and `password_list.txt` next to `SHA256_brute_force.py`, stopping early once all target hashes have been matched.
* **Interactive Terminal UI:** Features custom ANSI color codes, a typing-effect helper, centered ASCII banners, status prefixes (`[*]`, `[+]`, `[!]`, `[X]`, `[~]`), and clean handling for `OSError` and `KeyboardInterrupt`.

## File Structure

```text
hash-tools/
├── SHA256_brute_force.py
├── SHA256_brute_force_README.md
├── inputhash.txt
└── password_list.txt
```

## Requirements

* Python 3.x (standard library only: `hashlib`, `os`, `pathlib`, `sys`, `time`)

## Usage

Place your target hash(es) in `inputhash.txt` and candidate passwords in `password_list.txt` next to the script, then run:

```text
python SHA256_brute_force.py
```

The terminal will display loaded targets, report any matches along with the attempt count, and print a summary when finished.

## Responsible Use Notice

Use this utility only on hashes, systems, or test data that you own or have explicit authorization to test.
