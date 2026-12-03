#!/usr/bin/env python


# =============================================================================================
# Date:         2026-12-03
# Script Name:  Decode_Fernet.py
# Author:       omegazyph
# Updated:      2026-12-03
# Description:  Decrypts a Fernet token read from Encoded_Message.txt using a symmetric key
#               read from Fernet_Key.key (AES-128-CBC with HMAC-SHA256 authentication) and
#               writes the recovered plaintext message to Decoded_Message.txt.
# ==============================================================================================


class Imports:
    """Container for standard and optional library imports."""

    # Import operating system interface helpers for clearing the terminal screen
    import os

    # Import pathlib for resolving file paths relative to this script directory
    import pathlib

    # Import standard output and flush controls for character-by-character output
    import sys

    # Import time utilities for character delays during typewriter printing
    import time

    # Import Fernet and InvalidToken for symmetric authenticated decryption and error handling
    from cryptography.fernet import Fernet, InvalidToken


class Color_Codes:
    """Define bold ANSI escape sequences for colored terminal output."""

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
        # Loop through each line so multi-line ASCII art renders row by row
        for line in logo_text.splitlines():
            # Skip blank lines so the logo stays compact without extra gaps
            if line:
                fuctions.print_color(f"{Color_Codes.BOLD}{color}{line}{Color_Codes.RESET}")


class fuctions:
    """Container for terminal output, banner, file names, and Fernet helpers."""

    # Key file containing the shared symmetric Fernet key
    KEY_FILE_NAME = "Fernet_Key.key"

    # Input file containing the encrypted Fernet token
    INPUT_FILE_NAME = "Encoded_Message.txt"

    # Output file receiving the decrypted plaintext message
    OUTPUT_FILE_NAME = "Decoded_Message.txt"

    @staticmethod
    def print_color(text, color=Color_Codes.CYAN):
        """Print text one character at a time with a short delay for a typing effect."""
        # Apply the chosen ANSI color code before writing characters
        Imports.sys.stdout.write(color)

        # Write each character individually and flush stdout so the typing delay is visible
        for character in text:
            Imports.sys.stdout.write(character)
            Imports.sys.stdout.flush()
            Imports.time.sleep(0.01)

        # Reset ANSI formatting and print a newline at the end of the line
        print(Color_Codes.RESET)

    @staticmethod
    def print_ascii_banner(banner_title="Default Title Starting"):
        """Print a dynamically centered starting or section ASCII banner."""
        # Set the total character width for the top and bottom border lines
        total_width = 65

        # Measure the banner title and calculate spaces needed to center it
        title_length = len(banner_title)
        padding = (total_width - title_length) // 2

        # Build the leading space string and horizontal border line
        leading_spaces = " " * padding
        separator_line = "=" * total_width

        # Render the top border, centered title text, and bottom border
        fuctions.print_color(f"{Color_Codes.PURPLE}{separator_line}{Color_Codes.RESET}")
        fuctions.print_color(f"{Color_Codes.BOLD}{Color_Codes.BLUE}{leading_spaces}{banner_title}{Color_Codes.RESET}")
        fuctions.print_color(f"{Color_Codes.PURPLE}{separator_line}{Color_Codes.RESET}")

    @staticmethod
    def print_message(message_type, message_text=""):
        """Unified message printing method using ANSI color formatting."""
        # Match message_type to its corresponding symbol prefix and ANSI color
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
            # Fall back to standard uncolored output when no category matches
            print(message_text)


class Main_Process:
    """Main entry for file-based Fernet symmetric message decryption."""

    @staticmethod
    def run():
        """Main execution entry point."""
        # Clear the console screen using cls on Windows or clear on Unix-like systems
        Imports.os.system("cls" if Imports.os.name == "nt" else "clear")

        try:
            # Display the Omegazyph ASCII logo and section banner
            logo.print_logo()
            fuctions.print_ascii_banner("Decode Fernet")

            # Anchor all file paths to the directory where Decode_Fernet.py resides
            current_directory = Imports.pathlib.Path(__file__).resolve().parent
            key_file_path = current_directory / fuctions.KEY_FILE_NAME
            encoded_file_path = current_directory / fuctions.INPUT_FILE_NAME
            decoded_file_path = current_directory / fuctions.OUTPUT_FILE_NAME

            print()

            # Verify that Fernet_Key.key exists in the script folder before reading
            if not key_file_path.is_file():
                fuctions.print_message("error", f"The key file {key_file_path.name} was not found in the folder.")
                fuctions.print_message("info", f"Expected path: {key_file_path}")
                return

            # Verify that Encoded_Message.txt exists in the script folder before reading
            if not encoded_file_path.is_file():
                fuctions.print_message("error", f"The file {encoded_file_path.name} was not found in the folder.")
                fuctions.print_message("info", f"Expected path: {encoded_file_path}")
                return

            # Read the Fernet key bytes and strip any trailing newline or whitespace
            with open(key_file_path, "rb") as key_file:
                encryption_key = key_file.read().strip()

            if not encryption_key:
                fuctions.print_message("error", f"The key file {key_file_path.name} is empty.")
                return

            # Read the encrypted Fernet token bytes and strip any trailing whitespace
            with open(encoded_file_path, "rb") as encoded_file:
                encoded_token = encoded_file.read().strip()

            if not encoded_token:
                fuctions.print_message("warning", f"The file {encoded_file_path.name} is empty. Nothing to decode.")
                return

            fuctions.print_message("info", f"Loaded key from {key_file_path.name}.")
            fuctions.print_message("info", f"Loaded encoded message from {encoded_file_path.name}.")
            print()

            # Initialize the Fernet cipher and verify HMAC authentication during decryption
            fernet_cipher = Imports.Fernet(encryption_key)
            decrypted_bytes = fernet_cipher.decrypt(encoded_token)
            decoded_message = decrypted_bytes.decode("utf-8")

            # Write the recovered plaintext message to Decoded_Message.txt
            with open(decoded_file_path, "w", encoding="utf-8") as decoded_file:
                decoded_file.write(decoded_message)

            fuctions.print_message("info", f"Saved decoded message to {decoded_file_path.name}.")
            fuctions.print_message("success", f"Decoded Message:\n{decoded_message}")
            print()
            fuctions.print_message("status", "Process Complete.")

        except Imports.InvalidToken:
            # Triggered when the key does not match or the token has been modified/corrupted
            fuctions.print_message(
                "error",
                "Decryption failed: invalid key or corrupted/modified encoded message.",
            )

        except UnicodeDecodeError as decode_error:
            # Handle cases where decrypted bytes are not valid UTF-8 text
            fuctions.print_message("error", f"UTF-8 decode error: {decode_error}")

        except ValueError as key_error:
            # Handle malformed Fernet keys cleanly
            fuctions.print_message("error", f"Invalid Fernet key format in {key_file_path.name}: {key_error}")

        except OSError as file_error:
            # Handle file read/write permission or disk errors cleanly
            fuctions.print_message("error", f"File error: {file_error}")

        except KeyboardInterrupt:
            # Exit gracefully if the user presses Ctrl+C during execution
            print()
            fuctions.print_message("warning", "Operation cancelled by user.")


# Run main only when the file is executed directly rather than imported
if __name__ == "__main__":
    Main_Process.run()