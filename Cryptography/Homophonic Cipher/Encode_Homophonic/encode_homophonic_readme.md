# Encode_Homophonic.py

A Python script that encodes plaintext messages from `plaintext.txt` into homophonic ciphertext using random symbol selection from `cipher_map.json`, formats the ciphertext into 50-character lines, and writes the output to `ciphertext.txt`.

## Features

* **Homophonic Substitution:** Randomly selects one substitute symbol per character from the lists defined in `cipher_map.json` to reduce single-letter frequency patterns.
* **Automatic Line Wrapping:** Formats encoded output into clean 50-character blocks (`textwrap.fill`) before saving to `ciphertext.txt`.
* **Path-Safe File Resolution:** Uses `pathlib` anchored to the script's directory so `cipher_map.json`, `plaintext.txt`, and `ciphertext.txt` resolve reliably from any working directory.
* **Error Handling & Terminal UI:** Validates missing or empty files and invalid JSON cleanly, paired with custom ASCII branding and color-coded status messages.

## Folder Structure

```text
Homophonic_Cipher/
└── Encode_Homophonic/
    ├── README.md                 # Encoder documentation
    ├── Encode_Homophonic.py      # Main encoding script
    ├── cipher_map.json           # Homophonic substitution dictionary
    ├── plaintext.txt             # Input plaintext message
    └── ciphertext.txt            # Output wrapped ciphertext
```

## Requirements

* **Python 3.7+** (no external packages required; uses Python's built-in standard library).

## Usage

1. **Navigate to the encoder folder:**

   ```bash
   cd Homophonic_Cipher/Encode_Homophonic
   ```

2. **Prepare input files:**
   * Ensure `cipher_map.json` is present in `Encode_Homophonic/`.
   * Add the message you want to encode into `plaintext.txt`.

3. **Run the encoder:**

   ```bash
   python Encode_Homophonic.py
   ```

4. **Retrieve your output:**
   * The encoded, 50-character-wrapped ciphertext is written to `ciphertext.txt`.

## Author

* **Author:** omegazyph
* **Created:** 2025-10-07
* **Updated:** 2026-12-04
