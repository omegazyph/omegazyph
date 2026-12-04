# Decode_Homophonic.py

A Python script that decodes wrapped homophonic ciphertext from `ciphertext.txt` back into plaintext using a length-sorted reverse lookup map generated from `cipher_map.json`, saving the recovered text to `decrypted.txt`.

## Features

* **Newline-Safe Parsing:** Strips line-wrapping newlines (`\n` and `\r`) from `ciphertext.txt` before scanning so multi-character symbols are never split across line breaks.
* **Longest-Match Reverse Lookup:** Sorts all substitute symbols by length descending so multi-character symbols match accurately before shorter ones.
* **Path-Safe File Resolution:** Uses `pathlib` anchored to the script's directory so `cipher_map.json`, `ciphertext.txt`, and `decrypted.txt` resolve reliably from any working directory.
* **Error Handling & Terminal UI:** Validates missing or empty files and malformed JSON cleanly, paired with custom ASCII branding and color-coded terminal alerts.

## Folder Structure

```text
Homophonic_Cipher/
└── Decode_Homophonic/
    ├── README.md                 # Decoder documentation
    ├── Decode_Homophonic.py      # Main decoding script
    ├── cipher_map.json           # Shared homophonic substitution dictionary
    ├── ciphertext.txt            # Input wrapped ciphertext
    └── decrypted.txt             # Output recovered plaintext
```

## Requirements

* **Python 3.7+** (no external packages required; uses Python's built-in standard library).

## Usage

1. **Navigate to the decoder folder:**

   ```bash
   cd Homophonic_Cipher/Decode_Homophonic
   ```

2. **Prepare input files:**
   * Place the shared `cipher_map.json` and the encrypted `ciphertext.txt` inside `Decode_Homophonic/`.

3. **Run the decoder:**

   ```bash
   python Decode_Homophonic.py
   ```

4. **Review the decoded message:**
   * The recovered plaintext prints in the terminal and is written to `decrypted.txt`.

## Author

* **Author:** omegazyph
* **Created:** 2025-12-29
* **Updated:** 2026-12-04
