# Encode_Fernet.py

A Python script that performs symmetric authenticated encryption on text files using the **Fernet** specification (`AES-128-CBC` encryption with `HMAC-SHA256` authentication) from the `cryptography` library.

Designed for two-party secret sharing with built-in key management: it automatically reuses an existing `Fernet_Key.key` file or prompts you to rotate to a new key whenever a key needs to be replaced.

## Features

* **File-Based Workflow:** Reads plaintext from `Message.txt` and outputs the encrypted token to `Encoded_Message.txt`.
* **Smart Key Management & Rotation:**
  * Automatically generates `Fernet_Key.key` on first run.
  * Detects existing keys on subsequent runs and prompts you to either **keep** the current key or generate a **new** one.
* **Authenticated Encryption:** Uses `cryptography.fernet.Fernet` (`AES-128-CBC` + `HMAC-SHA256`) to ensure both confidentiality and message integrity.
* **Path-Safe Resolution:** Uses `pathlib` anchored to the script's directory so files are always found regardless of where the script is launched from.
* **Custom Terminal UI:** Features ASCII branding, dynamic banners, color-coded status alerts, and typewriter-style console output.

## Folder Structure

Place `Encode_Fernet.py` and `Message.txt` inside the `Fernet/Encode_Fernet/` directory. The script will generate `Fernet_Key.key` and `Encoded_Message.txt` automatically inside that same folder:

```text
Fernet/
└── Encode_Fernet/
    ├── Encode_Fernet.py      # Main encryption script
    ├── Message.txt           # Input file containing your plaintext message
    ├── Fernet_Key.key        # Generated or reused 32-byte URL-safe base64 key
    └── Encoded_Message.txt   # Output file containing the encrypted Fernet token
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
   cd Fernet/Encode_Fernet
   ```

2. **Create your message file:**
   Create a file named `Message.txt` inside `Fernet/Encode_Fernet/` and type the message you want to encrypt.

3. **Run the script:**

   ```bash
   python Encode_Fernet.py
   ```

4. **Manage your key:**
   * **First run:** A new `Fernet_Key.key` is created automatically and displayed in the terminal.
   * **Subsequent runs:** You will be prompted:

     ```text
     Do you want a NEW key or KEEP the old one? (new/keep) [keep]:
     ```

     * Press **Enter** or type `keep` to reuse your existing shared key.
     * Type `new` to rotate the key and overwrite `Fernet_Key.key` with a fresh one.

5. **Share safely:**
   * Send `Encoded_Message.txt` (or the token inside) to the recipient.
   * Share `Fernet_Key.key` over a **separate, secure channel** so the key and encrypted payload are never transmitted together.

## Security Best Practices

* **Never commit keys to version control:** Add `*.key` and `Encoded_Message.txt` to your `.gitignore` file.
* **Rotate compromised keys immediately:** If you suspect your key has been exposed, run the script and select `new` to generate a replacement key, then re-encrypt your message.
* **Separate channels:** Always send the key and the encrypted message through different communication methods.

## Author

* **Author:** omegazyph
* **Created:** 2025-12-24
* **Updated:** 2026-12-03
