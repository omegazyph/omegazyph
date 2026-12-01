# OMEGAZYPH SHA-256 Brute Force (`SHA256_Brute_force.sh`)

A terminal-based Bash script that runs dictionary-based brute-force matching against one or more SHA-256 target hashes loaded from `inputhash.txt` using candidate passwords from `password_list.txt`.

## Technical Overview

* **Dictionary Brute Force:** SHA-256 is a one-way cryptographic hash function rather than reversible encryption. The script hashes candidate entries from `password_list.txt` and compares them against target hashes read from `inputhash.txt`.

* **Dual-Mode Newline Checking:** For each sanitized candidate entry, the script generates both a newline-terminated SHA-256 digest (`printf "%s\n"`) and a raw byte-stream digest (`printf "%s"`) so matches work across different hashing methods.

* **Multi-Target & Script-Anchored Paths:** The script resolves `script_directory` from `BASH_SOURCE[0]`, loads all non-empty, non-comment target hashes from `inputhash.txt` (normalized to lowercase), tests candidates against unmatched targets, and stops early once every target hash is cracked.

## File Structure

```text
hash-tools/
├── ReadMe.md
├── SHA256_Brute_force.sh
├── inputhash.txt
└── password_list.txt
```

## Requirements

* `bash`
* Core utilities: `sha256sum`, `awk`, `tr`, `xargs`, `printf`, `sleep`

## Usage

Make the script executable and run it:

```bash
chmod +x SHA256_Brute_force.sh
./SHA256_Brute_force.sh
```

### Example `inputhash.txt`

Place one SHA-256 hash per line (blank lines and lines starting with `#` are ignored):

```text
# Target SHA-256 hashes
5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8
```

### Example `password_list.txt`

Place one candidate password per line:

```text
admin
password
letmein
```

## Responsible Use Notice

Use this script only on systems, accounts, or test data that you own or have explicit authorization to test.
