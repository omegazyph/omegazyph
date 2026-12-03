# OMEGAZYPH Caesar Cipher Decoder (`Decode_Caesar_Cipher.py`)

A terminal-based Python utility that reads an encoded message from `Decode.txt`, decodes lowercase letters using a forward Caesar cipher shift key (`1`–`25`), and writes the decoded output to `Decoded_text.txt` in the same directory as the script.

## How It Works

* **Script-Anchored Paths:** Uses `Imports.pathlib.Path(__file__).resolve().parent` to locate `Decode.txt` and write `Decoded_text.txt` right next to `Decode_Caesar_Cipher.py`, regardless of your current working directory.

* **Key Validation:** Prompts for an integer decryption shift key between `1` and `25`, re-prompting on non-numeric or out-of-range inputs.

* **Caesar Shift Logic:** Converts input text to lowercase and shifts lowercase English letters (`a`–`z`) forward by `(index + key) % 26` to reverse the backward encoding shift while leaving spaces, numbers, and punctuation unchanged.

* **Interactive Terminal UI:** Features custom ANSI color codes, a typing-effect helper, centered ASCII banners, status prefixes (`[*]`, `[+]`, `[!]`, `[X]`, `[~]`), and graceful handling for `OSError` and `KeyboardInterrupt`.

## File Structure

```bash
Cryptography/
└── Caesar_Cipher/
    └── Decode_code/
        ├── Decode_Caesar_Cipher.py
        ├── Decode_Caesar_Cipher_README.md
        ├── Decode.txt
        └── Decoded_text.txt
```

## Requirements

* Python 3.x (standard library only: `os`, `pathlib`, `sys`, `time`)

## Usage

Place your encoded message in `Decode.txt` next to the script, then run:

```bash
python Decode_Caesar_Cipher.py
```

When prompted:

1. Enter the integer decryption shift key between `1` and `25` that matches the key used to encode the message.

2. Check `Decoded_text.txt` in the same folder for your decoded message.

## Responsible Use Notice

Use this utility only for educational purposes, authorized cryptography exercises, or data you own.
