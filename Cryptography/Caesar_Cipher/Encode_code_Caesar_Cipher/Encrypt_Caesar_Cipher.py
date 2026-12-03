#!/usr/bin/env python


# ============================================================================================================
# Date:         2024-01-06
# Script name:  Caesar Cipher
# Author:       omegazyph
# Updated:      2026-11-30
# Description:  This program encodes a message from a file using the Caesar cipher and puts it in a new file.
# ============================================================================================================


class Imports:
    """Container for standard and optional library imports."""

    # Import operating system interface helpers for clearing the terminal screen
    import os

    # Import standard output and flush controls for character-by-character output
    import sys

    # Import time utilities for character delays during typewriter printing
    import time

    # Import Path from pathlib for resolving file paths relative to this script from pathlib import Path
    from pathlib import Path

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

    # Alphabet constant and default input/ouptut filenames
    LOWERCASE_ALPHABET = "abcdefghijklmnopqrstuvwxyz"
    INPUT_FILE_NAME = "plain_text.txt"
    OUTPUT_FILE_NAME = "Coded_text.txt"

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
    def prompt_for_key():
        '''Promt the user for a valid integer shift key'''
        while True:
            try:
                raw_key = input("\nEnter the encryption key for encodeing (1-25): ").strip()
                shift_key = int(raw_key)

                # Ensure the shit key value falls within 1 to 25 range
                if 1 <= shift_key <= 25:
                    return shift_key

                fuctions.print_message("warning","Invalid key. Please enter an number between 1 and 25.")
            except ValueError:
                fuctions.print_message("error", "Invalid key. Please enter a vaild number")

    @staticmethod
    def encode_caesar_text( source_text, shift_key ):
        '''Encode lowercase letters in source_text by shifting backwards by shift_key'''
        encode_char = []
        alphabet_lenth = len(fuctions.LOWERCASE_ALPHABET)

        for current_char in source_text:
            # Shift only lowercase letters; keep spaces, punctuation and others
            if current_char in fuctions.LOWERCASE_ALPHABET:
                alphabet_index = fuctions.LOWERCASE_ALPHABET.find(current_char)
                shifted_index = (alphabet_index - shift_key) % alphabet_lenth
                encode_char.append(fuctions.LOWERCASE_ALPHABET[shifted_index])
            else:
                encode_char.append(current_char)
        return "".join(encode_char)

class Main_Process:
    '''Main entry for caesar cipher'''

    @staticmethod
    def run():
        """Main execution entry point."""
        
        # Resolve paths relative to this script's folder so file I/O stays predictable
        script_folder = Imports.Path(__file__).resolve().parent
        input_file_path = script_folder / fuctions.INPUT_FILE_NAME
        output_file_path = script_folder / fuctions.OUTPUT_FILE_NAME

        # Clear the terminal screen based on the operating system
        Imports.os.system("cls" if Imports.os.name == "nt" else "clear")
        
        # Display the straup logo and banner
        logo.print_logo()
        fuctions.print_ascii_banner("Encode Ceasar Cipher")

        # to open a file with the meassage to read
        try:
            # Verify the source file exists before attempting to read 
            if not input_file_path.is_file():
                fuctions.print_message("error",f"Source file ({input_file_path}) was not found.")
                return
            
            with open(input_file_path, "r", encoding="utf-8") as source_handle:
                plain_text_content = source_handle.read()

            # Get a valid shift key and transform the message
            shift_key = fuctions.prompt_for_key()
            encoded_message = fuctions.encode_caesar_text(plain_text_content, shift_key)

            with open(output_file_path, "w", encoding="utf-8")as output_handle:
                output_handle.write(encoded_message)

            fuctions.print_message("success", f"Encode message written to {output_file_path}\n")
            fuctions.print_message("status", "Process Complete")
            
        except OSError as file_error:
            fuctions.print_message("error",f"Error reading file: {file_error}")

        except KeyboardInterrupt:
            print()
            fuctions.print_message("warning","Operation cancalled by user.")



# Run main only when the file is executed directly rather than imported
if __name__ == "__main__":
    Main_Process.run()