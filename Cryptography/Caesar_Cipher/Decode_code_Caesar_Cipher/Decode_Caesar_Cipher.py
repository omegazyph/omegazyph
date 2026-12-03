#!/usr/bin/env python


# =============================================================================================
# Date:         2026-01-29
# Script Name:  Decode_Caesar_Cipher.py
# Author:       omegazyph
# Updated:      2026-12-03
# Description:  This program decodes a message from a file using the Caesar cipher and saves the
#               output to a new file. It uses pathlib for robust path management on Windows 11.
# ==============================================================================================


class Imports:
    """Container for standard and optional library imports."""

    # Import operating system interface helpers for clearing the terminal screen
    import os

    # Import pathlib for resolving file paths relative to this script
    import pathlib

    # Import standard output and flush controls for character-by-character output
    import sys

    # Import time utilities for character delays during typewriter printing
    import time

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
        # Print each non-empty line so multi-line ASCII art renders cleanly
        for line in logo_text.splitlines():
            if line:
                fuctions.print_color(f"{Color_Codes.BOLD}{color}{line}{Color_Codes.RESET}")

class fuctions:
    """Container for terminal output, banner, and status message helpers."""

    # Alphabet constant and default input/output filenames
    LOWERCASE_ALPHABET = "abcdefghijklmnopqrstuvwxyz"
    INPUT_FILE_NAME = "Decode.txt"
    OUTPUT_FILE_NAME = "Decoded_text.txt"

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

class Main_Process:
    """Main entry for Decode Caesar cipher."""

    @staticmethod
    def run():
        """Main execution entry point."""
        # Clear the terminal screen based on the operating system
        Imports.os.system("cls" if Imports.os.name == "nt" else "clear")

        # Display the startup logo and banner
        logo.print_logo()
        fuctions.print_ascii_banner("Decode Caesar Cipher")

        # Use pathlib to find the directory where this script is saved
        # This prevents 'File Not Found' errors in VS Code
        current_directory = Imports.pathlib.Path(__file__).resolve().parent

        # Define the input and output file paths relative to the script location
        input_file_path = current_directory / fuctions.INPUT_FILE_NAME
        output_file_path = current_directory / fuctions.OUTPUT_FILE_NAME

        try:
            # Check if the input file exists before trying to open it
            if not input_file_path.is_file():
                fuctions.print_message("error", f"The file {input_file_path.name} was not found in the folder.")
                fuctions.print_message("info", f"Expected path: {input_file_path}")
                return

            # Open the file with the message to read
            with open(input_file_path, "r", encoding="utf-8") as file_input:
                content = file_input.read().lower()

            while True:
                try:
                    # Get the key from user input and convert it to an integer
                    key = int(input("Enter the Decryption key for decoding (1-25): ").strip())
                    print()
                    # Check if the key is within the valid range
                    if 1 <= key <= 25:
                        break
                    else:
                        fuctions.print_message("warning", "Invalid key. Please enter an integer between 1 and 25.")
                except ValueError:
                    fuctions.print_message("error", "Invalid key. Please enter a valid integer.")

            outgoing_message = ""
            alphabet_length = len(fuctions.LOWERCASE_ALPHABET)

            # Iterate through each character in the input message
            for character in content:
                if character in fuctions.LOWERCASE_ALPHABET:
                    # Shift forward by key to reverse the encoder's backward shift
                    index = fuctions.LOWERCASE_ALPHABET.find(character)
                    new_index = (index + key) % alphabet_length
                    outgoing_message += fuctions.LOWERCASE_ALPHABET[new_index]
                else:
                    # Keep spaces, punctuation, and non-alphabet characters unchanged
                    outgoing_message += character

            # Write the decoded message to the output file
            with open(output_file_path, "w", encoding="utf-8") as file_output:
                file_output.write(outgoing_message)

            fuctions.print_message("success", f"The decoded message has been saved to: {output_file_path.name}")
            fuctions.print_message("status", "Process Complete.")

        except OSError as file_error:
            fuctions.print_message("error", f"File error ({output_file_path}): {file_error}")
            return

        except KeyboardInterrupt:
            print()
            fuctions.print_message("warning", "Operation cancelled by user.")


# Execute the function only when run directly
if __name__ == "__main__":
    Main_Process.run()