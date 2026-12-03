#!/usr/bin/env python


# =============================================================================================
# Date:         2025-12-24
# Script Name:  Encode_Fernet.py
# Author:       omegazyph
# Updated:      2026-12-03
# Description:  Encrypts a message read from Message.txt into Encoded_Message.txt using a
#               Fernet key (AES-128-CBC with HMAC-SHA256 authentication). When Fernet_Key.key
#               already exists, asks the user whether to keep the old key or generate a new one.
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

    # Import Fernet for symmetric authenticated encryption (AES-128-CBC + HMAC-SHA256)
    from cryptography.fernet import Fernet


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
    """Container for terminal output, banner, message, and Fernet configuration helpers."""

    # Plaintext source file containing the message to be encrypted
    INPUT_FILE_NAME = "Message.txt"

    # Key file storing the Fernet secret key so it can be shared and reused or rotated
    KEY_FILE_NAME = "Fernet_Key.key"

    # Output file receiving the Fernet token after encryption completes
    OUTPUT_FILE_NAME = "Encoded_Message.txt"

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
    """Main entry for file-based Fernet symmetric message encryption."""

    @staticmethod
    def run():
        """Main execution entry point."""
        # Clear the console screen using cls on Windows or clear on Unix-like systems
        Imports.os.system("cls" if Imports.os.name == "nt" else "clear")

        try:
            # Display the Omegazyph ASCII logo and section banner
            logo.print_logo()
            fuctions.print_ascii_banner("Encode Fernet")

            # Anchor all file paths to the directory where Encode_Fernet.py resides
            current_directory = Imports.pathlib.Path(__file__).resolve().parent
            message_file_path = current_directory / fuctions.INPUT_FILE_NAME
            key_file_path = current_directory / fuctions.KEY_FILE_NAME
            output_file_path = current_directory / fuctions.OUTPUT_FILE_NAME

            print()

            # Stop early with a clear error if Message.txt does not exist
            if not message_file_path.is_file():
                fuctions.print_message("error", f"The file {message_file_path.name} was not found in the folder.")
                fuctions.print_message("info", f"Expected path: {message_file_path}")
                return

            # Read the plaintext message from Message.txt using UTF-8 encoding
            with open(message_file_path, "r", encoding="utf-8") as message_file:
                original_message = message_file.read()

            # Avoid encrypting empty or whitespace-only message files
            if not original_message.strip():
                fuctions.print_message("warning", f"The file {message_file_path.name} is empty. Nothing to encode.")
                return

            fuctions.print_message("info", f"Loaded message from {message_file_path.name}.")
            print()

            # Check if a key file already exists so we can keep it or generate a replacement
            if key_file_path.is_file():
                # Read and strip whitespace from the existing Fernet key file
                with open(key_file_path, "rb") as existing_key_file:
                    existing_key = existing_key_file.read().strip()

                fuctions.print_message("info", f"Found existing key file: {key_file_path.name}")

                # Ask the user whether to rotate to a new key or keep the existing one
                key_choice = input(
                    "Do you want a NEW key or KEEP the old one? (new/keep) [keep]: "
                ).strip().lower()
                print()

                # Generate and save a brand-new key if requested
                if key_choice in ("n", "new"):
                    encryption_key = Imports.Fernet.generate_key()
                    with open(key_file_path, "wb") as new_key_file:
                        new_key_file.write(encryption_key)
                    fuctions.print_message("warning", f"Created a NEW key and updated {key_file_path.name}.")
                    fuctions.print_message("warning", f"New Key: {encryption_key.decode('utf-8')}")
                    fuctions.print_message("warning", "Send this new key to the other person over a separate channel.")

                # Reuse the existing key when keep/old or Enter is chosen
                elif key_choice in ("", "k", "keep", "o", "old"):
                    if not existing_key:
                        fuctions.print_message("error", f"{key_file_path.name} is empty.")
                        return
                    encryption_key = existing_key
                    fuctions.print_message("info", f"Keeping the OLD key from {key_file_path.name}.")

                # Default safely to keeping the existing key on unrecognized input
                else:
                    fuctions.print_message("warning", "Unrecognized choice. Keeping the OLD key by default.")
                    if not existing_key:
                        fuctions.print_message("error", f"{key_file_path.name} is empty.")
                        return
                    encryption_key = existing_key
            else:
                # Create a new Fernet key file on first run when no key file is present
                encryption_key = Imports.Fernet.generate_key()
                with open(key_file_path, "wb") as key_file:
                    key_file.write(encryption_key)
                fuctions.print_message("info", f"Created new key file: {key_file_path.name}")
                fuctions.print_message("warning", f"Generated Key: {encryption_key.decode('utf-8')}")
                fuctions.print_message("warning", "Send this key to the other person over a separate channel.")

            # Initialize the Fernet cipher (validates key formatting immediately)
            fernet_cipher = Imports.Fernet(encryption_key)
            print()

            # Convert the UTF-8 message string to bytes and encrypt it into a Fernet token
            message_bytes = original_message.encode("utf-8")
            encoded_message = fernet_cipher.encrypt(message_bytes)

            # Save the encrypted token bytes to Encoded_Message.txt in the script directory
            with open(output_file_path, "wb") as output_file:
                output_file.write(encoded_message)

            fuctions.print_message("info", f"Saved encoded message to {output_file_path.name}.")
            fuctions.print_message("success", f"Encoded Message: {encoded_message.decode('utf-8')}")
            print()
            fuctions.print_message("status", "Process Complete.")

        except ValueError as key_error:
            # Handle malformed or invalid Fernet keys cleanly
            fuctions.print_message("error", f"Invalid Fernet key format in {key_file_path.name}: {key_error}")

        except OSError as file_error:
            # Handle file read/write permission or disk errors cleanly
            fuctions.print_message("error", f"File error: {file_error}")

        except KeyboardInterrupt:
            # Exit gracefully if the user presses Ctrl+C during prompts or typing output
            print()
            fuctions.print_message("warning", "Operation cancelled by user.")


# Run main only when the file is executed directly rather than imported
if __name__ == "__main__":
    Main_Process.run()