# Decode.py — Vigenere Cipher Decoder

`Decode.py` decrypts Vigenere-encoded UTF-8 files back into readable plaintext when you know the original keyword.

## Features

* **Interactive File Prompts:** Prompts for the encrypted input filename, output destination filename, and decryption keyword.
* **Automatic Path Fallback:** Resolves filenames from the current working directory first, falling back to the folder containing `Decode.py`.
* **Exact Reverse Shifting:** Reverses the Vigenere offset on lowercase letters (`a–z`) while preserving punctuation, whitespace, and formatting.
* **Safe File I/O:** Reports clear status and error messages if a file is missing, unreadable, or invalidly encoded.

## Usage

Run the decoder from your terminal:

```bash
python Decode.py
```

### Step-by-Step Walkthrough

1. Ensure your ciphertext file (for example, `encoded.txt`) is in your current directory or the script folder.
2. Enter the **ciphertext filename** when prompted (e.g., `encoded.txt`).
3. Enter the **output filename** for the decrypted text (e.g., `decoded.txt`).
4. Enter the exact **keyword** used during encryption (e.g., `secret`).
5. Open the generated output file to verify the restored plaintext.

## How the Decryption Works

For each lowercase letter in the ciphertext, the script subtracts the aligned keyword letter's offset modulo 26:

$$
\text{Original Index} = (\text{Encoded Index} - \text{Keyword Index}) \bmod 26
$$
