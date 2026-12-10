#!/usr/bin/env python

# ==============================================================================
# Date:         2024-02-05
# Script Name:  Decode.py
# Author:       omegazyph
# Updated:      2026-12-10
# Description:  This program decodes a Vigenere cipher file into another file
#               in the script directory with omegazyph terminal styling
#               and status messages.
# ==============================================================================


class Imports:
    """Container for standard and optional library imports."""

    # Import operating system interface helpers for paths and clearing the screen
    import os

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


class Cipher_Tools:
    """Container for Vigenere cipher decryption operations."""

    # Alphabet constant representing the lowercase letters for decryption
    ALPHABET = "abcdefghijklmnopqrstuvwxyz"

    @staticmethod
    def vigenere_decode(message, keyword):
        """
        Decrypt a message encrypted with the Vigenere Cipher.

        Args:
            message (str): The encrypted message text.
            keyword (str): The lowercase keyword used when encrypting.

        Returns:
            str: The decoded message with non-alphabet characters preserved.
        """
        keyword_phrase = ""
        keyword_index = 0

        # Build the keyword phrase aligned with lowercase alphabetic characters
        for character in message:
            if keyword_index >= len(keyword):
                keyword_index = 0
            if character in Cipher_Tools.ALPHABET:
                keyword_phrase += keyword[keyword_index]
                keyword_index += 1
            else:
                keyword_phrase += character

        decoded_message = ""
        alphabet_size = len(Cipher_Tools.ALPHABET)

        # Shift each lowercase alphabetic character backward by the Vigenere offset
        for index in range(len(message)):
            if message[index] in Cipher_Tools.ALPHABET:
                encoded_character_index = Cipher_Tools.ALPHABET.find(message[index])
                offset_index = Cipher_Tools.ALPHABET.find(keyword_phrase[index])
                original_character_index = (encoded_character_index - offset_index) % alphabet_size
                decoded_message += Cipher_Tools.ALPHABET[original_character_index]
            else:
                decoded_message += message[index]

        return decoded_message


class UserInput:
    """Container for interactive file and keyword input helpers."""

    @staticmethod
    def get_script_directory():
        """
        Return the full directory path where this script is stored.

        Returns:
            str: Absolute path to the directory containing this script.
        """
        return Imports.os.path.dirname(Imports.os.path.abspath(__file__))

    @staticmethod
    def resolve_input_file(entered_name):
        """
        Resolve an input filename by checking the current working directory first,
        then checking the directory containing this script.

        Args:
            entered_name (str): Filename entered by the user.

        Returns:
            str: Path to an existing file, or the original entered name if not found.
        """
        # Check current working directory first
        if Imports.os.path.isfile(entered_name):
            return entered_name

        # Fall back to the folder where this script is located when only a name is given
        script_directory = UserInput.get_script_directory()
        script_relative_path = Imports.os.path.join(script_directory, entered_name)

        if Imports.os.path.isfile(script_relative_path):
            return script_relative_path

        return entered_name

    @staticmethod
    def resolve_output_file(entered_name):
        """
        Resolve an output filename so plain filenames save into the script directory.

        Args:
            entered_name (str): Output filename or path chosen by the user.

        Returns:
            str: Target path for writing the decoded file.
        """
        # If the user entered a directory path, keep that explicit path
        if Imports.os.path.dirname(entered_name):
            return entered_name

        # Otherwise place the file inside the folder where this script resides
        script_directory = UserInput.get_script_directory()
        return Imports.os.path.join(script_directory, entered_name)

    @staticmethod
    def get_file_contents():
        """
        Prompt the user for the filename and read the file contents.

        Returns:
            str: The contents of the file.
        """
        while True:
            entered_name = input(f"{Color_Codes.BOLD}{Color_Codes.CYAN}Enter the filename: {Color_Codes.RESET}").strip()

            if not entered_name:
                fuctions.print_message("warning", "Please enter a valid filename.")
                continue

            resolved_path = UserInput.resolve_input_file(entered_name)

            try:
                with open(resolved_path, "r", encoding="utf-8") as input_file:
                    file_contents = input_file.read()

                fuctions.print_message("success", f"Loaded file '{resolved_path}' successfully.")
                fuctions.print_message("info", "Contents of the file:")
                print(file_contents)
                return file_contents

            except FileNotFoundError:
                fuctions.print_message("error", f"File '{entered_name}' not found.")
            except PermissionError:
                fuctions.print_message("error", f"Permission error: Unable to read file '{resolved_path}'.")
            except UnicodeDecodeError:
                fuctions.print_message("error", f"Unable to decode '{resolved_path}' as UTF-8 text.")
            except OSError as os_error:
                fuctions.print_message("error", f"Operating system error reading '{resolved_path}': {os_error}")

    @staticmethod
    def get_keyword():
        """
        Prompt the user for a non-empty lowercase alphabetic Vigenere keyword.

        Returns:
            str: The validated lowercase keyword.
        """
        while True:
            vigenere_keyword = input(f"{Color_Codes.BOLD}{Color_Codes.CYAN}Enter your keyword: {Color_Codes.RESET}").strip()

            # Validate that the keyword is non-empty and contains only lowercase letters
            if vigenere_keyword and all(character.isalpha() and character.islower() for character in vigenere_keyword):
                return vigenere_keyword

            fuctions.print_message("error", "Invalid characters in the keyword. Please use only lowercase letters.")


class Main_Process:
    """Main execution container for the Vigenere Cipher decoder."""

    @staticmethod
    def run():
        """Main execution entry point."""
        # Clear the terminal screen based on the operating system
        Imports.os.system("cls" if Imports.os.name == "nt" else "clear")

        # Display the startup logo and banner
        logo.print_logo()
        fuctions.print_ascii_banner("Vigenere Cipher Decoder")

        # Warn the user to confirm the input file is accessible
        fuctions.print_message("warning", "Make sure your target file is in the current directory or script folder!")

        # Get file contents and cipher keyword from the user
        file_contents = UserInput.get_file_contents()
        vigenere_keyword = UserInput.get_keyword()

        if file_contents:
            # Prompt for the destination filename or fall back to default_filename.txt
            user_input = input(
                f"{Color_Codes.BOLD}{Color_Codes.CYAN}Enter the output filename or press Enter for default_filename.txt: {Color_Codes.RESET}"
            ).strip()

            if user_input:
                output_file_name = user_input
            else:
                output_file_name = "default_filename.txt"

            resolved_output_path = UserInput.resolve_output_file(output_file_name)

            fuctions.print_message("info", f"Using output file name: {resolved_output_path}")
            fuctions.print_message("status", "Decrypting file contents with Vigenere Cipher...")

            decoded_output = Cipher_Tools.vigenere_decode(file_contents, vigenere_keyword)

            try:
                with open(resolved_output_path, "w", encoding="utf-8") as output_file:
                    output_file.write(decoded_output)
                fuctions.print_message("success", f"Decrypted message saved to '{resolved_output_path}'.")
            except PermissionError:
                fuctions.print_message("error", f"Permission error: Unable to write to '{resolved_output_path}'.")
            except OSError as os_error:
                fuctions.print_message("error", f"Operating system error writing '{resolved_output_path}': {os_error}")
        else:
            fuctions.print_message("warning", "The input file is empty; no output file was written.")

        # Display the ending banner
        fuctions.print_ascii_banner("Vigenere Cipher Complete")


# Run main only when the file is executed directly rather than imported
if __name__ == "__main__":
    Main_Process.run()
