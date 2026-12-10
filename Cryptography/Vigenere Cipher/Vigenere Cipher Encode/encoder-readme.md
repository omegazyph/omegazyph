# Encode_code.py — Vigenere Cipher Encoder

`Encode_code.py` encrypts UTF-8 plaintext files using a repeating alphabetic keyword and writes the resulting ciphertext to an output file.

## Features

* **Interactive File Prompts:** Prompts for an input plaintext filename, output destination filename, and alphabetic keyword.
* **Automatic Path Fallback:** Searches your current working directory first and falls back to the script's directory if only a filename is provided.
* **Character Preservation:** Shifts lowercase letters (`a–z`) using the Vigenere cipher table while keeping spaces, numbers, punctuation, and newlines untouched.
* **Clear Error Handling:** Gracefully handles missing files, empty inputs, permission issues, and non-UTF-8 files.

## Usage

Run the encoder from your terminal:

```bash
python Encode_code.py
```

### Step-by-Step Walkthrough

1. Place your plaintext file (for example, `message.txt`) in your current working directory or the same folder as `Encode_code.py`.
2. Enter the **input filename** when prompted (e.g., `message.txt`).
3. Enter the **output filename** where the encoded text will be saved (e.g., `encoded.txt`).
4. Enter a **keyword** containing alphabetic letters (e.g., `secret`).
5. Confirm the `[+]` success message indicating your ciphertext file has been written.

## How the Cipher Works

For each lowercase letter in the plaintext, the script aligns the next letter of your repeating keyword and shifts forward through the 26-letter alphabet:

$$
\text{Encoded Index} = (\text{Plaintext Index} + \text{Keyword Index}) \bmod 26
$$
