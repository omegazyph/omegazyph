# Homophonic Cipher Suite

A modular, file-based Python implementation of a **Homophonic Substitution Cipher**. Each plaintext character maps to multiple possible ciphertext symbols in `cipher_map.json` to flatten letter frequency distributions—similar to classical polyalphabetic and homophonic ciphers such as the Zodiac 340.

This directory separates encoding and decoding into two self-contained sub-folders—`Encode_Homophonic/` and `Decode_Homophonic/`—each with its own script, local input/output files, and documentation.

## Folder Structure

```text
Homophonic_Cipher/
├── README.md                     # Overview of the Homophonic Cipher suite
├── Encode_Homophonic/
│   ├── README.md                 # Encoder documentation
│   ├── Encode_Homophonic.py      # Encodes plaintext.txt into ciphertext.txt
│   ├── cipher_map.json           # Shared homophonic substitution key
│   ├── plaintext.txt             # Plaintext input message
│   └── ciphertext.txt            # Wrapped ciphertext output (50 chars wide)
└── Decode_Homophonic/
    ├── README.md                 # Decoder documentation
    ├── Decode_Homophonic.py      # Decodes ciphertext.txt into decrypted.txt
    ├── cipher_map.json           # Shared homophonic substitution key
    ├── ciphertext.txt            # Input ciphertext to decode
    └── decrypted.txt             # Recovered plaintext output
```

## Modules

* **`Encode_Homophonic/` (`Encode_Homophonic.py`):** Reads plaintext from `plaintext.txt`, randomly selects substitute symbols from `cipher_map.json`, wraps the output to 50 characters per line, and writes the result to `ciphertext.txt`.
* **`Decode_Homophonic/` (`Decode_Homophonic.py`):** Reads wrapped ciphertext from `ciphertext.txt`, strips line-break formatting, builds a length-sorted reverse lookup map from `cipher_map.json`, and writes the recovered text to `decrypted.txt`.

## End-to-End Workflow

1. **Requirements:**
   * **Python 3.7+** (uses only Python standard library modules: `json`, `os`, `pathlib`, `random`, `sys`, `time`, `textwrap`).

2. **Encode a message (`Homophonic_Cipher/Encode_Homophonic/`):**
   * Place `cipher_map.json` and your plaintext message in `plaintext.txt`.
   * Run `python Encode_Homophonic.py` to generate the 50-character-wrapped `ciphertext.txt`.

3. **Decode a message (`Homophonic_Cipher/Decode_Homophonic/`):**
   * Place `cipher_map.json` and `ciphertext.txt` into `Homophonic_Cipher/Decode_Homophonic/`.
   * Run `python Decode_Homophonic.py` to reconstruct the plaintext and save it to `decrypted.txt`.

## Author

* **Author:** omegazyph
* **Created:** 2025-10-07
* **Updated:** 2026-12-04
