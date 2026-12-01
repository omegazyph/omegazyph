# SHA-256 Hash Generator (`SHA256_generator.sh`)

An interactive Bash utility that takes a user-provided password string, generates its SHA-256 hash, displays the result in the terminal with styled typewriter output, and optionally exports the hash to a local file.

## Project Structure

```bash
cipher_project/
├── ReadMe.md
└── src/
    ├── SHA256_generator.sh
    └── inputhash.txt          # Generated in src/ when saved
```

## Features

* **Interactive Password Prompt:** Prompts the user for a string to hash with visible input so entries can be verified before hashing.
* **SHA-256 Hashing:** Computes the SHA-256 digest using `sha256sum` (preserving a trailing newline via `printf "%s\n"` to match standard `echo` hashing behavior).
* **Local File Export:** Resolves the script's own directory via `BASH_SOURCE[0]` so `inputhash.txt` is always saved alongside `SHA256_generator.sh` rather than in a parent or arbitrary working directory.
* **Styled Terminal Output:**
  * Displays the `OMEGAZYPH` ASCII startup logo and centered 65-character section banners.
  * Renders text with a configurable character-by-character typewriter effect (`print_color`).
  * Uses standardized status prefixes and ANSI colors (`[*]`, `[+]`, `[~]`, `[!]`, `[X]`).

## Requirements

* **Bash** (`bash` 4.0 or newer recommended)
* **`sha256sum`** (standard on most Linux distributions and Git Bash for Windows)
* **`awk`**

## Usage

1. Make the script executable:

   ```bash
   chmod +x src/SHA256_generator.sh
   ```

2. Run the script:

   ```bash
   ./src/SHA256_generator.sh
   ```

3. Enter the password or string you want to hash when prompted.

4. Choose `y` or `n` when asked whether to save the resulting hash to `inputhash.txt` in the script's directory.

## Customization

* **Typewriter Speed:** Adjust the default delay (`typing_delay="${3:-0.002}"`) inside `print_color` to speed up or slow down terminal output.
* **Banner Width:** Change `total_width=65` in `print_ascii_banner` to adjust the width of the horizontal banner dividers.
