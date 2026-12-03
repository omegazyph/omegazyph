#!/usr/bin/env python

# ==========================================================================================
# Date:         2026-01-03
# Script Name:  SHA256_generator.py
# Author:       omegazyph
# Updated:      2026-11-30
# Description:  Prompts for a password, generates its SHA-256 digest, and optionally
#               saves the hash to inputhash.txt in the same folder as the script.
# File Structure:
#   hash-tools/
#     └── SHA256_generator.py
# ==========================================================================================


class Imports:
    """Container for standard library modules used by the SHA-256 generator."""

    # Import hashlib for cryptographic SHA-256 hash generation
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
    """Container for terminal formatting, hashing, and file saving helpers."""

    # Output file name matching the original Bash script target
    OUTPUT_FILE_NAME = "inputhash.txt"

    @staticmethod
    def print_color(text, color=Color_Codes.CYAN):
        """Print text one character at a time with a short delay for a typing effect."""
        # Apply the selected ANSI color before writing characters
        Imports.sys.stdout.write(color)
        # Write each character and flush standard output immediately so delays appear live
        for character in text:
            Imports.sys.stdout.write(character)
            Imports.sys.stdout.flush()
            Imports.time.sleep(0.01)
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
    def save_hash_to_file(hash_value, file_path=OUTPUT_FILE_NAME):
        """Write hash_value to file_path and report success or failure."""
        try:
            # Open with write mode so previous contents in inputhash.txt are replaced cleanly
            with open(file_path, "w", encoding="utf-8") as output_handle:
                output_handle.write(f"{hash_value}\n")
            fuctions.print_message("success", f"Hash saved to {file_path}")
        except OSError as file_error:
            # Report file system errors explicitly without hiding the failure reason
            fuctions.print_message(
                "error", f"Failed to write to {file_path}: {file_error}"
            )


class Main_Process:
    """Main execution container for the SHA-256 hash generator."""

    @staticmethod
    def main():
        """Main execution entry point."""
        # Get the folder that holds this Python script
        script_folder = Imports.Path(__file__).resolve().parent

        # Put inputhash.txt right next to the script
        output_file = script_folder / fuctions.OUTPUT_FILE_NAME

        # Clear the terminal screen based on the operating system
        Imports.os.system("cls" if Imports.os.name == "nt" else "clear")

        # Display startup branding and section banner
        logo.print_logo()
        fuctions.print_ascii_banner("SHA-256 HASH GENERATOR v1.2")

        try:
            # Prompt for the password to hash
            entered_password = input("Enter the password to hash: ")
            print()

            # Match Bash's trailing newline behavior when hashing terminal input
            payload_with_newline = f"{entered_password}\n"
            generated_hash = fuctions.compute_sha256(payload_with_newline)

            # Display the generated SHA-256 hash inside a clear separator block
            fuctions.print_message("info", "Generated SHA-256 Hash:")
            print("-" * 64)
            print(f"{Color_Codes.BOLD}{Color_Codes.GREEN}{generated_hash}{Color_Codes.RESET}")
            print("-" * 64)

            # Ask whether to save the hash to inputhash.txt next to the script
            save_choice = input(
                f"Would you like to save this to {fuctions.OUTPUT_FILE_NAME}? (y/n): "
            ).strip()

            if save_choice.lower() == "y":
                fuctions.save_hash_to_file(generated_hash, output_file)
            else:
                fuctions.print_message("info", "Hash was not saved.")

            fuctions.print_message("status", "Process Complete.")

        except KeyboardInterrupt:
            # Handle Control + C cleanly without a raw traceback
            print()
            fuctions.print_message("warning", "Operation cancelled by user.")


# Run main only when the file is executed directly rather than imported
if __name__ == "__main__":
    Main_Process.main()