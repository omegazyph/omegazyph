# Decode_Fernet.py

A Python script that decrypts Fernet tokens back into plaintext messages using symmetric authenticated encryption (`AES-128-CBC` encryption with `HMAC-SHA256` authentication) from the `cryptography` library.

Designed to pair with `Encode_Fernet.py` in a two-party secret sharing setup: it reads your shared `Fernet_Key.key` and encrypted `Encoded_Message.txt` from the local folder, verifies message authenticity, and writes the recovered text to `Decoded_Message.txt`.

## Features

* **File-Based Decryption:** Reads the shared key from `Fernet_Key.key` and the encrypted token from `Encoded_Message.txt`, then writes the plaintext output to `Decoded_Message.txt`.
* **Integrity & Key Verification:** Uses `cryptography.fernet.Fernet` (`HMAC-SHA256` verification) to detect mismatched keys, tampered tokens, or corrupted data before displaying or saving plaintext.
* **Clear Error Handling:** Catches missing or empty files, malformed Fernet keys, invalid tokens (`InvalidToken`), UTF-8 decoding errors, file I/O issues, and `Ctrl+C` interrupts cleanly.
* **Path-Safe Resolution:** Uses `pathlib` anchored to the script's directory so files resolve consistently regardless of where you run the script from.
* **Custom Terminal UI:** Features ASCII branding, dynamic banners, color-coded status alerts, and typewriter-style console output.

## Folder Structure

Place `Decode_Fernet.py`, `Fernet_Key.key`, and `Encoded_Message.txt` inside the `Fernet/Decode_Fernet/` directory. When decryption succeeds, the script creates `Decoded_Message.txt` in that same folder:

```text
Fernet/
└── Decode_Fernet/
    ├── Decode_Fernet.py      # Main decryption script
    ├── Fernet_Key.key        # Shared 32-byte URL-safe base64 key
    ├── Encoded_Message.txt   # Input file containing the encrypted Fernet token
    └── Decoded_Message.txt   # Output file containing the decrypted plaintext message
```

## Requirements

* **Python 3.7+**
* **`cryptography` library**

Install the required dependency via `pip`:

```bash
pip install cryptography
```

## Usage

1. **Navigate to the script folder:**

   ```bash
   cd Fernet/Decode_Fernet
   ```

2. **Place the key and encoded message in the folder:**
   Save the shared key as `Fernet_Key.key` and the encrypted token as `Encoded_Message.txt` inside `Fernet/Decode_Fernet/`.

3. **Run the script:**

   ```bash
   python Decode_Fernet.py
   ```

4. **Review the decoded message:**
   Once verified and decrypted, the plaintext is displayed in the terminal and written to `Decoded_Message.txt`.

## Security Best Practices

* **Keep keys and tokens out of version control:** Make sure `*.key`, `Encoded_Message.txt`, and `Decoded_Message.txt` are excluded in your `.gitignore` file.
* **Receive keys over a separate channel:** Always obtain `Fernet_Key.key` through a different channel than `Encoded_Message.txt`.
* **Handle `InvalidToken` errors carefully:** If decryption fails with an invalid key or corrupted message alert, verify that you are using the matching key and that `Encoded_Message.txt` was not altered in transit.

## Author

* **Author:** omegazyph
* **Created:** 2025-12-24
* **Updated:** 2026-12-03
