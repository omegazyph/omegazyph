# Fernet Cryptography Suite

A modular, file-based symmetric encryption and decryption suite built with Python and the `cryptography.fernet` module (`AES-128-CBC` encryption with `HMAC-SHA256` authentication).

This directory organizes encryption and decryption into two dedicated sub-folders—`Encode_Fernet/` and `Decode_Fernet/`—each with its own script, local input/output files, and documentation.

## Folder Structure

```text
Fernet/
├── README.md                 # Overview of the Fernet suite
├── Encode_Fernet/
│   ├── README.md             # Encoder documentation
│   ├── Encode_Fernet.py      # Encrypts Message.txt into Encoded_Message.txt
│   ├── Message.txt           # Plaintext input message
│   ├── Fernet_Key.key        # Generated or reused symmetric key
│   └── Encoded_Message.txt   # Output Fernet token
└── Decode_Fernet/
    ├── README.md             # Decoder documentation
    ├── Decode_Fernet.py      # Decrypts Encoded_Message.txt into Decoded_Message.txt
    ├── Fernet_Key.key        # Shared symmetric key used for decryption
    ├── Encoded_Message.txt   # Input Fernet token to decrypt
    └── Decoded_Message.txt   # Recovered plaintext output
```

## Modules

* **`Encode_Fernet/` (`Encode_Fernet.py`):** Reads plaintext from `Message.txt`, prompts whether to keep an existing `Fernet_Key.key` or generate a new one, encrypts the message into a Fernet token, and writes it to `Encoded_Message.txt`.
* **`Decode_Fernet/` (`Decode_Fernet.py`):** Reads `Fernet_Key.key` and `Encoded_Message.txt`, verifies token integrity and key validity via HMAC authentication, and writes the recovered plaintext to `Decoded_Message.txt`.

## End-to-End Workflow

1. **Install dependencies:**

   ```bash
   pip install cryptography
   ```

2. **Encode a message (`Fernet/Encode_Fernet/`):**
   * Add your plaintext to `Message.txt`.
   * Run `python Encode_Fernet.py` and choose whether to keep your existing key or generate a new `Fernet_Key.key`.
   * Retrieve the encrypted token from `Encoded_Message.txt`.

3. **Decode a message (`Fernet/Decode_Fernet/`):**
   * Place `Fernet_Key.key` and `Encoded_Message.txt` into `Fernet/Decode_Fernet/`.
   * Run `python Decode_Fernet.py` to verify authenticity and write the plaintext to `Decoded_Message.txt`.

## Security Notes

* **Exclude secrets from Git:** Keep `*.key` (along with sensitive message or token files as needed) listed in your `.gitignore` file.
* **Separate channels:** Share `Fernet_Key.key` over a different communication channel than `Encoded_Message.txt`.
* **Key strength:** Standard Fernet keys are randomly generated 256-bit keys (split into 128-bit encryption and 128-bit signing keys), making direct brute-force attacks impractical in classical or quantum computing. Practical security depends on protecting the key file itself.

## Author

* **Author:** omegazyph
* **Created:** 2025-12-24
* **Updated:** 2026-12-03
