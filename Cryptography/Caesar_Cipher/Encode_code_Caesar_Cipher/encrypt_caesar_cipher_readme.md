# OMEGAZYPH Caesar Cipher Encoder (`Encrypt_Caesar_Cipher_4.py`)

A terminal-based Python utility that reads a message from `plain_text.txt`, encodes lowercase letters using a backward Caesar cipher shift key (`1`–`25`), and writes the encoded output to `Coded_text.txt` in the same directory as the script.

## How It Works

* **Script-Anchored Paths:** Uses `Imports.Path(__file__).resolve().parent` to locate `plain_text.txt` and write `Coded_text.txt` right next to `Encrypt_Caesar_Cipher_4.py`, regardless of your current working directory.
* **Key Validation:** Prompts for an integer shift key between `1` and `25`, re-prompting on non-numeric or out-of-range inputs.
* **Caesar Shift Logic:** Shifts lowercase English letters (`a`–`z`) backward by `(alphabet_index - shift_key) % 26` while leaving uppercase letters, numbers, spaces, and punctuation unchanged.
* **Interactive Terminal UI:** Features custom ANSI color codes, a typing-effect helper, centered ASCII banners, status prefixes (`[*]`, `[+]`, `[!]`, `[X]`, `[~]`), and graceful handling for `OSError` and `KeyboardInterrupt`.

## File Structure

```text
Cryptography/
└── Caesar_Cipher/
    └── Encode_code/
        ├── Encrypt_Caesar_Cipher_4.py
        ├── Encrypt_Caesar_Cipher_4_README.md
        ├── plain_text.txt
        └── Coded_text.txt
```

## Requirements

* Python 3.x (standard library only: `os`, `pathlib`, `sys`, `time`)

## Usage

Place your message in `plain_text.txt` next to the script, then run:

```text
python Encrypt_Caesar_Cipher_4.py
```

When prompted:

1. Enter an integer encryption shift key between `1` and `25`.
2. Check `Coded_text.txt` in the same folder for your encoded message.

## Responsible Use Notice

Use this utility only for educational purposes, authorized cryptography exercises, or data you own.
