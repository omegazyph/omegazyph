# Omegazyph Vigenere Cipher Suite

A unified command-line cryptography toolkit built in Python for encoding, decoding, and cracking Vigenere-encrypted text files. Every utility shares the `Omegazyph` terminal interface, color-coded status messages, and automatic file path resolution.

## Project Structure

```text
vigenere_cipher_suite/
|-- README.md                 # Suite overview and quick-start guide
|-- README_Encode.md          # Documentation for Encode_code_3.py
|-- README_Decode.md          # Documentation for Decode.py
|-- README_BruteForce.md      # Documentation for brute_Force_3.py
|-- Encode_code.py          # Vigenere text file encoder
|-- Decode.py                 # Vigenere text file decoder
|-- brute_Force.py          # Wordlist-based Vigenere cracker with readability scoring
|-- word_list.txt              # Sample candidate keyword list (one word per line)
```

## Shared Suite Features

* **Unified Terminal Branding:** Consistent `Omegazyph` startup ASCII logo, centered section banners, and color-coded status markers (`[+]`, `[*]`, `[~]`, `[!]`, `[X]`).
* **Smart File Path Resolution:** Input files are checked in the current working directory first, automatically falling back to the directory where the script resides.
* **Non-Alphabet Preservation:** Spaces, punctuation, digits, and line breaks remain intact while lowercase alphabetic characters are shifted.
* **Standard Library Only:** Built exclusively with Python's built-in modules (`os`, `re`, `sys`, `time`, `types`)—no external `pip` packages required.

## Requirements

* **Python:** Python 3.9 or higher
* **Terminal:** Any ANSI-compatible terminal (Windows Terminal, PowerShell, Linux, or macOS)

## Quick Start

1. **Encode a plaintext file:**

   ```bash
   python Encode_code.py
   ```

2. **Decode an encrypted file using a known keyword:**

   ```bash
   python Decode.py
   ```

3. **Crack an encrypted file using a wordlist:**

   ```bash
   python brute_Force.py
   ```

## Individual Script Documentation

* [Encoder Guide (`Encode_code.py`)](README_Encode.md)
* [Decoder Guide (`Decode.py`)](README_Decode.md)
* [Wordlist Brute-Force Cracker Guide (`brute_Force.py`)](README_BruteForce.md)
