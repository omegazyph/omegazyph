# brute_Force.py — Vigenere Wordlist Cracker

`brute_Force.py` recovers unknown Vigenere keywords by testing candidate words from a dictionary/wordlist file, scoring every decrypted output for English readability, and displaying the top-ranked matches.

## Features

* **Wordlist-Based Attack:** Reads candidate keywords (one per line), filters out duplicates and non-alphabetic entries, and tests each valid lowercase keyword against the ciphertext.
* **Built-In Sample Mode:** Press `Enter` at the ciphertext prompt to test immediately against the included sample ciphertext without creating a separate file first.
* **English Readability Scoring:** Evaluates every candidate decryption by rewarding common English words (`the`, `and`, `is`, `to`, etc.) alongside standard English letter frequencies (`e`, `t`, `a`, `o`, `i`, `n`).
* **Clean Top-Match Display:** Ranks all candidates by score and displays only the top 5 results in a multi-line layout so your terminal stays readable.
* **Immutable Class Constants:** Uses `tuple` and `MappingProxyType` structures for static analysis compliance (`RUF012`).

## Preparing a Wordlist

Create a plain UTF-8 text file (such as `word_list.txt`) with **one candidate word per line**:

```text
alpha
cipher
secret
omega
shadow
```

* Blank lines, duplicate words, and entries with numbers or symbols are automatically skipped.
* Words are normalized to lowercase before testing.

## Usage

Run the wordlist cracker from your terminal:

```bash
python brute_Force.py
```

### Step-by-Step Walkthrough

1. Place your ciphertext file and wordlist file in your current directory or alongside `brute_Force.py`.
2. Enter your **ciphertext filename**, or press `Enter` to use the default sample text.
3. Enter your **wordlist filename** (for example, `word_list.txt`).
4. Review the **Top Decoded Candidates** banner, which lists the top 5 keywords, their readability scores, and the decrypted plaintext previews.

## Limitations

* **Dictionary Coverage:** `brute_Force.py` can only recover keywords present in the supplied wordlist. Randomly generated keys or words missing from your file will not appear in the results.
* **Short Ciphertexts:** Very short messages (only a few words) produce fewer English word matches, which can make readability scores closer together across candidates.
