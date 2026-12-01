#!/usr/bin/env python

# ==========================================================================================
# Date:         2026-11-30
# Script Name:  SHA256_brute_force.py
# Author:       omegazyph
# Updated:      2026-11-30
# Description:  Dictionary-based SHA-256 hash cracker that loads target hashes from
#               inputhash.txt and tests candidate passwords from password_list.txt
#               in the same folder as the script.
# ==========================================================================================


class Imports:
    """Container for standard library modules used by the SHA-256 brute-force tool."""

    # Import hashlib for cryptographic SHA-256 digest calculation
    import hashlib

    # Import operating system interface helpers for clearing the terminal screen
    import os

    # Import standard output and flush controls for character-by-character output
    import sys

    # Import time utilities for typing delays
    import time

    # Import Path from pathlib for resolving paths relative to the script location
    from pathlib import Path


class Color_Codes:
    """Define ANSI escape sequences for colored terminal output."""

    BLUE = "\033[1;34m"
    BOLD = "\033[1m"
    CYAN = "\033[1;36m"
    GREEN = "\033[1;32m"
    MAGENTA = "\033[38;2;255;0;144m"
    PURPLE = "\033[1;35m"
    RED = "\033[1;31m"
    RESET = "\033[0m"
    YELLOW = "\033[1;33m"


class logo:
    """Container for startup ASCII branding and display helpers."""

    # Store the custom ASCII logo so it can be printed cleanly at startup
    OMEGAZYPH_LOGO = r"""
       ___  __  __ _____ ____    _   ______     ______  _   _
      / _ \|  \/  | ____/ ___|  / \  |__  /\ \ / /  _ \| | | |
     | | | | |\/| |  _|| |  _  / _ \   / /  \ V /| |_) | |_| |
     | |_| | |  | | |__| |_| |/ ___ \ / /_   | | |  __/|  _  |
      \___/|_|  |_|_____\____/_/   \_/____|  |_| |_|   |_| |_|
                            OMEGAZYPH
    """

    @staticmethod
    def print_logo(logo_text=OMEGAZYPH_LOGO, color=Color_Codes.PURPLE):
        """Print the startup logo using the typing effect and color formatting."""
        # Print each non-empty line so multi-line ASCII art renders cleanly
        for line in logo_text.splitlines():
            if line:
                fuctions.print_color(f"{Color_Codes.BOLD}{color}{line}{Color_Codes.RESET}")


class fuctions:
    """Container for terminal formatting, hashing, and file handling helpers."""

    # Input file names located alongside the script
    WORDLIST_FILE_NAME = "password_list.txt"
    INPUT_HASH_FILE_NAME = "inputhash.txt"

    @staticmethod
    def print_color(text, color=Color_Codes.CYAN):
        """Print text one character at a time with a short delay for a typing effect."""
        # Apply the selected ANSI color before writing characters
        Imports.sys.stdout.write(color)
        # Write each character and flush standard output immediately so delays appear live
        for character in text:
            Imports.sys.stdout.write(character)
            Imports.sys.stdout.flush()
            Imports.time.sleep(0.002)
        # Reset terminal formatting and end the line
        print(Color_Codes.RESET)

    @staticmethod
    def print_ascii_banner(banner_title="Default Title Starting"):
        """Print a dynamically centered starting or section ASCII banner."""
        # Set the total character width for the banner border
        total_width = 65
        # Calculate leading spaces needed to center the title inside the banner width
        title_length = len(banner_title)
        padding = (total_width - title_length) // 2
        # Generate the exact amount of leading spaces for centering
        leading_spaces = " " * padding
        # Build the horizontal border line
        separator_line = "=" * total_width

        # Print the top border, centered title, and bottom border using the typing effect
        fuctions.print_color(f"{Color_Codes.PURPLE}{separator_line}{Color_Codes.RESET}")
        fuctions.print_color(f"{Color_Codes.BOLD}{Color_Codes.BLUE}{leading_spaces}{banner_title}{Color_Codes.RESET}")
        fuctions.print_color(f"{Color_Codes.PURPLE}{separator_line}{Color_Codes.RESET}")

    @staticmethod
    def print_message(message_type, message_text=""):
        """Unified message printing method using ANSI color formatting."""
        # Choose the prefix marker and ANSI color based on the message category
        if message_type == "error":
            fuctions.print_color(f"{Color_Codes.BOLD}{Color_Codes.RED}[X] {message_text}{Color_Codes.RESET}")
        elif message_type == "info":
            fuctions.print_color(f"{Color_Codes.BOLD}{Color_Codes.BLUE}[*] {message_text}{Color_Codes.RESET}")
        elif message_type == "status":
            fuctions.print_color(f"{Color_Codes.BOLD}{Color_Codes.MAGENTA}[~] {message_text}{Color_Codes.RESET}")
        elif message_type == "success":
            fuctions.print_color(f"{Color_Codes.BOLD}{Color_Codes.GREEN}[+] {message_text}{Color_Codes.RESET}")
        elif message_type == "warning":
            fuctions.print_color(f"{Color_Codes.BOLD}{Color_Codes.YELLOW}[!] {message_text}{Color_Codes.RESET}")
        else:
            # Print plain text when the message type does not match a known category
            print(message_text)

    @staticmethod
    def compute_sha256(plain_text):
        """Return the lowercase hexadecimal SHA-256 digest for plain_text."""
        # Encode the text as UTF-8 bytes before passing it to SHA-256
        encoded_bytes = plain_text.encode("utf-8")
        digest_object = Imports.hashlib.sha256(encoded_bytes)
        return digest_object.hexdigest()

    @staticmethod
    def load_target_hashes(hash_file_path):
        """Read non-empty, non-comment target hashes from hash_file_path."""
        target_hashes = []
        with open(hash_file_path, "r", encoding="utf-8", errors="replace") as hash_handle:
            for raw_line in hash_handle:
                # Strip carriage returns and surrounding whitespace
                cleaned_line = raw_line.replace("\r", "").strip()
                if not cleaned_line or cleaned_line.startswith("#"):
                    continue
                # Extract the first whitespace-separated token and normalize to lowercase
                first_token = cleaned_line.split()[0].lower()
                if first_token:
                    target_hashes.append(first_token)
        return target_hashes


class Main_Process:
    """Main execution container for the SHA-256 dictionary brute-force script."""

    @staticmethod
    def main():
        """Main execution entry point."""
        # Get the folder that holds this Python script so local files stay anchored
        script_folder = Imports.Path(__file__).resolve().parent
        wordlist_path = script_folder / fuctions.WORDLIST_FILE_NAME
        input_hash_path = script_folder / fuctions.INPUT_HASH_FILE_NAME

        # Clear the terminal screen based on the operating system
        Imports.os.system("cls" if Imports.os.name == "nt" else "clear")

        # Display startup branding and section banner
        logo.print_logo()
        fuctions.print_ascii_banner("SHA-256 BRUTE_FORCE v1.3")

        try:
            # Pre-flight check: verify both required input files exist next to the script
            if not wordlist_path.is_file():
                fuctions.print_message("error", f"Wordlist ({wordlist_path}) is missing.")
                return

            if not input_hash_path.is_file():
                fuctions.print_message("error", f"Target hash file ({input_hash_path}) is missing.")
                return

            target_hashes = fuctions.load_target_hashes(input_hash_path)
            total_targets = len(target_hashes)

            if total_targets == 0:
                fuctions.print_message("error", f"No valid target hashes found in {input_hash_path}.")
                return

            fuctions.print_message("status", "Starting Brute Force...")
            fuctions.print_message("info", f"Loaded {total_targets} target hash(es) from {input_hash_path}")

            for index, target_hash in enumerate(target_hashes, start=1):
                fuctions.print_message("info", f"Target [{index}]: {target_hash}")
            print()

            # Track remaining unmatched target hashes by index so each match is reported once
            remaining_hashes = list(target_hashes)
            attempt_count = 0
            matched_count = 0

            with open(wordlist_path, "r", encoding="utf-8", errors="replace") as wordlist_handle:
                for raw_word in wordlist_handle:
                    attempt_count += 1

                    # Remove Windows carriage returns and trim leading/trailing whitespace
                    clean_word = raw_word.replace("\r", "").strip()
                    if not clean_word:
                        continue

                    # Compute both newline-terminated and raw byte-stream SHA-256 digests
                    hash_with_newline = fuctions.compute_sha256(f"{clean_word}\n")
                    hash_without_newline = fuctions.compute_sha256(clean_word)

                    for target_index in range(total_targets):
                        current_target = remaining_hashes[target_index]
                        if not current_target:
                            continue

                        if hash_with_newline == current_target or hash_without_newline == current_target:
                            matched_count += 1
                            remaining_hashes[target_index] = ""

                            print()
                            fuctions.print_message("success", f"Match Found on attempt {attempt_count}!")
                            print("-" * 48)
                            fuctions.print_message("info", f"Password: {clean_word}")
                            fuctions.print_message("info", f"Hash:     {current_target}")
                            print("-" * 48)
                            print()

                            # Stop early once every target hash has been matched
                            if matched_count == total_targets:
                                break

                    if matched_count == total_targets:
                        break

            # Summary of results
            if matched_count == 0:
                fuctions.print_message(
                    "warning",
                    f"No matches found in {wordlist_path} ({attempt_count} lines checked).",
                )
            elif matched_count < total_targets:
                fuctions.print_message(
                    "warning",
                    f"Cracked {matched_count} of {total_targets} target hashes ({attempt_count} lines checked).",
                )
            else:
                fuctions.print_message(
                    "success",
                    f"All {total_targets} target hashes cracked ({attempt_count} lines checked).",
                )

            print()
            fuctions.print_message("status", "Process Complete.")
            print()

        except OSError as file_error:
            # Surface file access or I/O errors clearly instead of failing silently
            fuctions.print_message("error", f"File system error: {file_error}")
        except KeyboardInterrupt:
            # Handle Control + C cleanly without a raw traceback
            print()
            fuctions.print_message("warning", "Operation cancelled by user.")


# Run main only when the file is executed directly rather than imported
if __name__ == "__main__":
    Main_Process.main()