#!/usr/bin/env python


# =============================================================================================
# Date:         2024-01-06
# Script Name:  BruteForce_Caesar_Cipher.py
# Author:       omegazyph
# Updated:      2026-12-03
# Description:  This program reads an encrypted message from BruteForce.txt in the same folder,
#               tests keys 1 through 25 in both forward (+) and backward (-) shift directions
#               while preserving case, scores each result against common English words, and
#               displays the highest-scoring match automatically.
# ==============================================================================================


class Imports:
    """Container for standard and optional library imports."""

    # Import operating system interface helpers for clearing the terminal screen
    import os

    # Import pathlib for resolving file paths relative to this script
    import pathlib

    # Import regular expressions to extract clean words for English scoring
    import re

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
    """Container for terminal output, banner, message, scoring, and cipher helpers."""

    # Alphabet constants and input file name in the same directory
    LOWERCASE_ALPHABET = "abcdefghijklmnopqrstuvwxyz"
    UPPERCASE_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    INPUT_FILE_NAME = "BruteForce.txt"

    # Common English words used to automatically identify readable plaintext
    COMMON_ENGLISH_WORDS = (
        "a", "about", "after", "all", "also", "an", "and", "any", "are", "as",
        "at", "back", "be", "because", "been", "before", "but", "by", "can",
        "come", "could", "day", "do", "down", "even", "find", "first", "for",
        "from", "get", "give", "go", "good", "have", "he", "hello", "her",
        "here", "him", "his", "how", "i", "if", "in", "into", "is", "it",
        "its", "just", "know", "like", "look", "make", "me", "message", "more",
        "most", "my", "new", "no", "not", "now", "of", "on", "one", "only",
        "or", "other", "our", "out", "over", "people", "say", "secret", "see",
        "she", "so", "some", "take", "test", "text", "than", "that", "the",
        "their", "them", "then", "there", "these", "they", "thing", "think",
        "this", "time", "to", "two", "up", "use", "very", "want", "was", "way",
        "we", "well", "what", "when", "which", "who", "will", "with", "word",
        "work", "world", "would", "year", "you", "your",
    )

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
    def shift_text(source_text, shift_amount):
        """Shift letters in source_text by shift_amount while preserving case."""
        shifted_characters = []
        alphabet_length = len(fuctions.LOWERCASE_ALPHABET)

        for current_character in source_text:
            if current_character in fuctions.LOWERCASE_ALPHABET:
                # Shift lowercase letter within the lowercase alphabet
                current_index = fuctions.LOWERCASE_ALPHABET.find(current_character)
                target_index = (current_index + shift_amount) % alphabet_length
                shifted_characters.append(fuctions.LOWERCASE_ALPHABET[target_index])
            elif current_character in fuctions.UPPERCASE_ALPHABET:
                # Shift uppercase letter within the uppercase alphabet
                current_index = fuctions.UPPERCASE_ALPHABET.find(current_character)
                target_index = (current_index + shift_amount) % alphabet_length
                shifted_characters.append(fuctions.UPPERCASE_ALPHABET[target_index])
            else:
                # Leave spaces, numbers, and punctuation unchanged
                shifted_characters.append(current_character)

        return "".join(shifted_characters)

    @staticmethod
    def score_english_likeness(candidate_text):
        """Count how many words in candidate_text match common English words."""
        extracted_words = Imports.re.findall(r"[a-zA-Z]+", candidate_text.lower())
        if not extracted_words:
            return 0, 0

        matched_word_count = 0
        for word in extracted_words:
            if word in fuctions.COMMON_ENGLISH_WORDS:
                matched_word_count += 1

        return matched_word_count, len(extracted_words)


class Main_Process:
    """Main entry for file-based brute-force Caesar cipher analysis."""

    @staticmethod
    def run():
        """Main execution entry point."""
        # Clear the terminal screen based on the operating system
        Imports.os.system("cls" if Imports.os.name == "nt" else "clear")

        # Display the startup logo and banner
        logo.print_logo()
        fuctions.print_ascii_banner("Brute Force Caesar Cipher")

        # Resolve the input file path in the same directory as this script
        current_directory = Imports.pathlib.Path(__file__).resolve().parent
        input_file_path = current_directory / fuctions.INPUT_FILE_NAME

        try:
            # Verify that BruteForce.txt exists in the script folder before reading
            if not input_file_path.is_file():
                fuctions.print_message("error", f"The file {input_file_path.name} was not found in the folder.")
                fuctions.print_message("info", f"Expected path: {input_file_path}")
                return

            # Read the full encrypted text from BruteForce.txt
            with open(input_file_path, "r", encoding="utf-8") as file_input:
                cipher_text = file_input.read()

            if not cipher_text.strip():
                fuctions.print_message("warning", f"The file {input_file_path.name} is empty. Nothing to test.")
                return

            fuctions.print_message("info", f"Loaded cipher text from {input_file_path.name}.")
            print()

            alphabet_length = len(fuctions.LOWERCASE_ALPHABET)
            scored_candidates = []

            # Test every shift key (1-25) in both (+) and (-) directions and score each result
            for shift_key in range(1, alphabet_length):
                for direction_label, signed_shift in [("+", shift_key), ("-", -shift_key)]:
                    candidate_text = fuctions.shift_text(cipher_text, signed_shift)
                    matched_words, total_words = fuctions.score_english_likeness(candidate_text)
                    scored_candidates.append(
                        (matched_words, total_words, shift_key, direction_label, candidate_text)
                    )

            # Sort candidates so the highest English word count appears first
            scored_candidates.sort(key=lambda entry: entry[0], reverse=True)
            best_match = scored_candidates[0]
            best_score, total_words, best_key, best_direction, best_text = best_match

            if best_score > 0:
                fuctions.print_message(
                    "success",
                    f"Best Match Found -> Key {best_key:02d} ({best_direction}) | Matched {best_score}/{total_words} common words:"
                )
                print()
                print(best_text)
                print()
            else:
                # Fall back to listing all 25 keys only if no common English words matched
                fuctions.print_message(
                    "warning",
                    "No common English words matched automatically. Showing all 25 keys:"
                )
                print()
                for shift_key in range(1, alphabet_length):
                    forward_candidate = fuctions.shift_text(cipher_text, shift_key)
                    backward_candidate = fuctions.shift_text(cipher_text, -shift_key)
                    print(f"--- Key {shift_key:02d} ---")
                    print(f"  (+): {forward_candidate}")
                    print(f"  (-): {backward_candidate}")
                print()

            fuctions.print_message("status", "Process Complete.")

        except OSError as file_error:
            fuctions.print_message("error", f"File error ({input_file_path}): {file_error}")

        except KeyboardInterrupt:
            print()
            fuctions.print_message("warning", "Operation cancelled by user.")


# Execute the function only when run directly
if __name__ == "__main__":
    Main_Process.run()