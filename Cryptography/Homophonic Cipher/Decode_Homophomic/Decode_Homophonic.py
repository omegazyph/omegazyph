#!/usr/bin/env python


# =============================================================================================
# Date:         2026-12-04
# Script Name:  Decode_Homophonic.py
# Author:       omegazyph
# Updated:      2026-12-04
# Description:  Reads wrapped ciphertext from ciphertext.txt, builds a length-sorted
#               reverse substitution map from cipher_map.json, decodes the ciphertext
#               back to plaintext, and writes the result to decrypted.txt.
# ==============================================================================================


class Imports:
    """Container for standard library imports."""

    # Import json to load the homophonic substitution dictionary
    import json

    # Import os for clearing the console screen across operating systems
    import os

    # Import pathlib for resolving file paths relative to this script
    import pathlib

    # Import sys and time for character-by-character typewriter terminal output
    import sys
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

    # Store the custom ASCII logo so it prints cleanly at script startup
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
        # Iterate through each line so multi-line ASCII art renders cleanly
        for line in logo_text.splitlines():
            # Skip empty lines to keep vertical spacing tight
            if line:
                fuctions.print_color(f"{Color_Codes.BOLD}{color}{line}{Color_Codes.RESET}")


class fuctions:
    """Container for terminal output, banners, file names, and decoding logic."""

    # Default file names located inside the Decode_Homophonic directory
    MAP_FILE_NAME = "cipher_map.json"
    INPUT_FILE_NAME = "ciphertext.txt"
    OUTPUT_FILE_NAME = "decrypted.txt"

    @staticmethod
    def print_color(text, color=Color_Codes.CYAN):
        """Print text one character at a time with a short delay for a typing effect."""
        # Write the ANSI color code before printing characters
        Imports.sys.stdout.write(color)

        # Print each character and flush stdout so the delay is visible live
        for character in text:
            Imports.sys.stdout.write(character)
            Imports.sys.stdout.flush()
            Imports.time.sleep(0.01)

        # Reset terminal colors and finish the line
        print(Color_Codes.RESET)

    @staticmethod
    def print_ascii_banner(banner_title="Default Title Starting"):
        """Print a dynamically centered starting or section ASCII banner."""
        # Set total banner width to match the project standard
        total_width = 65

        # Compute left padding so the banner title is centered
        title_length = len(banner_title)
        padding = (total_width - title_length) // 2

        # Construct leading spaces and border separator line
        leading_spaces = " " * padding
        separator_line = "=" * total_width

        # Print top border, centered title, and bottom border
        fuctions.print_color(f"{Color_Codes.PURPLE}{separator_line}{Color_Codes.RESET}")
        fuctions.print_color(f"{Color_Codes.BOLD}{Color_Codes.BLUE}{leading_spaces}{banner_title}{Color_Codes.RESET}")
        fuctions.print_color(f"{Color_Codes.PURPLE}{separator_line}{Color_Codes.RESET}")

    @staticmethod
    def print_message(message_type, message_text=""):
        """Unified message printing method using ANSI color formatting."""
        # Select prefix symbol and ANSI color by message category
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
            # Fall back to standard output when message_type is unrecognized
            print(message_text)

    @staticmethod
    def create_reverse_map(cipher_map):
        """Build a reverse lookup dictionary and a length-sorted list of substitutes."""
        reverse_map = {}
        all_substitutes = []

        # Map each substitute symbol back to its uppercase plaintext character
        for plaintext_character, substitute_list in cipher_map.items():
            for substitute in substitute_list:
                reverse_map[substitute] = plaintext_character.upper()
                all_substitutes.append(substitute)

        # Sort substitutes longest-first so multi-character codes match accurately
        all_substitutes.sort(key=len, reverse=True)
        return reverse_map, all_substitutes

    @staticmethod
    def decode_message(ciphertext, reverse_map, sorted_substitutes):
        """Decode wrapped ciphertext back into plaintext using pointer scanning."""
        # Strip line wrapping newlines before scanning symbols
        cleaned_ciphertext = ciphertext.replace("\n", "").replace("\r", "")

        decoded_characters = []
        index = 0
        total_length = len(cleaned_ciphertext)

        while index < total_length:
            matched_symbol = False

            # Check longest substitutes first at the current index
            for substitute in sorted_substitutes:
                substitute_length = len(substitute)
                if cleaned_ciphertext[index : index + substitute_length] == substitute:
                    decoded_characters.append(reverse_map[substitute])
                    index += substitute_length
                    matched_symbol = True
                    break

            # Keep unmapped characters (such as punctuation) as-is
            if not matched_symbol:
                decoded_characters.append(cleaned_ciphertext[index])
                index += 1

        return "".join(decoded_characters)


class Main_Process:
    """Main controller for file-based Homophonic Cipher decoding."""

    @staticmethod
    def run():
        """Main execution entry point."""
        # Clear screen according to operating system
        Imports.os.system("cls" if Imports.os.name == "nt" else "clear")

        try:
            # Render startup logo and banner
            logo.print_logo()
            fuctions.print_ascii_banner("Homophonic Cipher Decoder")

            # Resolve file paths relative to this script's folder
            current_directory = Imports.pathlib.Path(__file__).resolve().parent
            map_file_path = current_directory / fuctions.MAP_FILE_NAME
            input_file_path = current_directory / fuctions.INPUT_FILE_NAME
            output_file_path = current_directory / fuctions.OUTPUT_FILE_NAME

            print()

            # Verify cipher_map.json exists before reading
            if not map_file_path.is_file():
                fuctions.print_message("error", f"Cipher map not found: {map_file_path.name}")
                return

            # Verify ciphertext.txt exists before reading
            if not input_file_path.is_file():
                fuctions.print_message("error", f"Input file not found: {input_file_path.name}")
                return

            # Load the JSON substitution map and build reverse lookup structures
            with open(map_file_path, "r", encoding="utf-8") as map_file:
                cipher_map = Imports.json.load(map_file)

            if not cipher_map:
                fuctions.print_message("error", f"{map_file_path.name} is empty.")
                return

            reverse_map, sorted_substitutes = fuctions.create_reverse_map(cipher_map)

            # Read the ciphertext message
            with open(input_file_path, "r", encoding="utf-8") as input_file:
                ciphertext_message = input_file.read()

            if not ciphertext_message.strip():
                fuctions.print_message("warning", f"{input_file_path.name} is empty. Nothing to decode.")
                return

            # Decode the ciphertext and save to decrypted.txt
            fuctions.print_message("status", f"Decoding {input_file_path.name}...")
            decrypted_message = fuctions.decode_message(
                ciphertext_message,
                reverse_map,
                sorted_substitutes,
            )

            with open(output_file_path, "w", encoding="utf-8") as output_file:
                output_file.write(decrypted_message)

            print()
            fuctions.print_message("success", f"Decoded message saved to {output_file_path.name}.")
            fuctions.print_message("success", f"Decoded Text: {decrypted_message}")
            print()
            fuctions.print_message("status", "Process Complete.")

        except Imports.json.JSONDecodeError as json_error:
            fuctions.print_message("error", f"Invalid JSON in cipher map: {json_error}")

        except OSError as file_error:
            fuctions.print_message("error", f"File error: {file_error}")

        except KeyboardInterrupt:
            print()
            fuctions.print_message("warning", "Decoding cancelled by user.")


# Execute main process only when run directly
if __name__ == "__main__":
    Main_Process.run()