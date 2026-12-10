#!/usr/bin/env python

# ==============================================================================
# Date:         2026-12-10
# Script Name:  brute_Force_3.py
# Author:       omegazyph
# Updated:      2026-12-10
# Description:  Cracks Vigenere cipher text using a candidate wordlist file,
#               scores decoded outputs for English readability, and displays
#               the top matches with omegazyph terminal styling.
# ==============================================================================


class Imports:
    """Container for standard and optional library imports."""

    # Import operating system interface helpers for paths and clearing the screen
    import os

    # Import regular expressions for extracting words and letter frequencies
    import re

    # Import standard output and flush controls for character-by-character output
    import sys

    # Import time utilities for character delays during typewriter printing
    import time

    # Import MappingProxyType to expose a read-only dictionary mapping
    from types import MappingProxyType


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
    """Container for Vigenere decryption, wordlist cracking, and text scoring."""

    # Lowercase alphabet constant for Vigenere shifting
    ALPHABET = "abcdefghijklmnopqrstuvwxyz"

    # Immutable tuple of common English words used to score decoded candidates
    COMMON_WORDS = (
        "a", "an", "and", "are", "as", "at", "be", "but", "by", "can", "do",
        "for", "from", "had", "has", "have", "he", "her", "him", "his", "how",
        "i", "if", "in", "into", "is", "it", "its", "just", "like", "make",
        "more", "my", "no", "not", "of", "on", "one", "only", "or", "other",
        "out", "over", "said", "see", "she", "so", "some", "that", "the",
        "their", "them", "then", "there", "these", "they", "this", "time",
        "to", "two", "up", "us", "use", "was", "we", "what", "when", "which",
        "who", "will", "with", "would", "you", "your"
    )

    # Read-only mapping of approximate frequency weights for common English letters
    ENGLISH_LETTER_WEIGHTS = Imports.MappingProxyType({
        "e": 12.7, "t": 9.1, "a": 8.2, "o": 7.5, "i": 7.0, "n": 6.7,
        "s": 6.3, "h": 6.1, "r": 6.0, "d": 4.3, "l": 4.0, "c": 2.8,
        "u": 2.8, "m": 2.4, "w": 2.4, "f": 2.2, "g": 2.0, "y": 2.0,
        "p": 1.9, "b": 1.5, "v": 1.0, "k": 0.8, "j": 0.15, "x": 0.15,
        "q": 0.10, "z": 0.07
    })

    @staticmethod
    def vigenere_decode(message, keyword):
        """
        Decrypt a Vigenere-encoded message using a lowercase keyword.

        Args:
            message (str): Ciphertext string to decrypt.
            keyword (str): Lowercase alphabetic keyword.

        Returns:
            str: Decrypted text with non-alphabet characters preserved.
        """
        keyword_phrase = ""
        keyword_index = 0

        # Align repeating keyword characters with lowercase letters in the message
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

        # Shift each lowercase letter backward by its matching keyword offset
        for index in range(len(message)):
            if message[index] in Cipher_Tools.ALPHABET:
                encoded_index = Cipher_Tools.ALPHABET.find(message[index])
                offset_index = Cipher_Tools.ALPHABET.find(keyword_phrase[index])
                original_index = (encoded_index - offset_index) % alphabet_size
                decoded_message += Cipher_Tools.ALPHABET[original_index]
            else:
                decoded_message += message[index]

        return decoded_message

    @staticmethod
    def score_plaintext(candidate_text):
        """
        Score decoded text based on common English word matches and letter weights.

        Args:
            candidate_text (str): Candidate decoded plaintext.

        Returns:
            float: Readability score where higher values indicate closer English text.
        """
        lower_text = candidate_text.lower()
        score = 0.0

        # Reward recognizable common English words
        words = Imports.re.findall(r"[a-z']+", lower_text)
        for word in words:
            cleaned_word = word.strip("'")
            if cleaned_word in Cipher_Tools.COMMON_WORDS:
                score += 15.0

        # Reward typical English letter distribution
        for character in lower_text:
            if character in Cipher_Tools.ENGLISH_LETTER_WEIGHTS:
                score += Cipher_Tools.ENGLISH_LETTER_WEIGHTS[character] * 0.1

        return round(score, 2)

    @staticmethod
    def crack_with_wordlist(ciphertext, word_list, top_results=5):
        """
        Test every candidate word in a wordlist against the ciphertext and
        return the highest-scoring decoded candidates.

        Args:
            ciphertext (str): Ciphertext string to crack.
            word_list (list[str]): Normalized lowercase candidate keywords.
            top_results (int): Maximum number of top matches to return.

        Returns:
            list[dict]: Ranked candidate results containing keyword, score, and text.
        """
        ranked_matches = []

        # Evaluate each candidate keyword from the wordlist
        for candidate_key in word_list:
            decoded_text = Cipher_Tools.vigenere_decode(ciphertext, candidate_key)
            readability_score = Cipher_Tools.score_plaintext(decoded_text)

            ranked_matches.append({
                "keyword": candidate_key,
                "score": readability_score,
                "plaintext": decoded_text
            })

        # Sort highest readability score first
        ranked_matches.sort(key=lambda item: item["score"], reverse=True)
        return ranked_matches[:top_results]


class UserInput:
    """Container for interactive file and wordlist input helpers."""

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
    def load_text_file(entered_name, label="file"):
        """
        Read UTF-8 text from a resolved file path with clear error messages.

        Args:
            entered_name (str): Filename entered by the user.
            label (str): Human-friendly label used in status messages.

        Returns:
            str or None: File contents if successful, otherwise None.
        """
        resolved_path = UserInput.resolve_input_file(entered_name)

        try:
            with open(resolved_path, "r", encoding="utf-8") as input_file:
                file_contents = input_file.read()

            fuctions.print_message("success", f"Loaded {label} '{resolved_path}' successfully.")
            return file_contents

        except FileNotFoundError:
            fuctions.print_message("error", f"{label.capitalize()} '{entered_name}' not found.")
            return None
        except PermissionError:
            fuctions.print_message("error", f"Permission error: Unable to read {label} '{resolved_path}'.")
            return None
        except UnicodeDecodeError:
            fuctions.print_message("error", f"Unable to decode '{resolved_path}' as UTF-8 text.")
            return None
        except OSError as os_error:
            fuctions.print_message("error", f"Operating system error reading '{resolved_path}': {os_error}")
            return None

    @staticmethod
    def get_ciphertext(default_ciphertext):
        """
        Prompt for a ciphertext filename or press Enter to use the sample text.

        Args:
            default_ciphertext (str): Default ciphertext fallback.

        Returns:
            str: Non-empty ciphertext string.
        """
        while True:
            user_entry = input(
                f"{Color_Codes.BOLD}{Color_Codes.CYAN}Enter ciphertext filename or press Enter for default sample: {Color_Codes.RESET}"
            ).strip()

            if not user_entry:
                fuctions.print_message("info", "Using default sample ciphertext.")
                return default_ciphertext

            loaded_text = UserInput.load_text_file(user_entry, "ciphertext file")
            if loaded_text is not None:
                if loaded_text.strip():
                    return loaded_text
                fuctions.print_message("warning", "The ciphertext file is empty. Try another file or press Enter.")

    @staticmethod
    def get_wordlist():
        """
        Prompt for a wordlist filename and extract unique lowercase alphabetic words.

        Returns:
            list[str]: Unique lowercase candidate keywords.
        """
        while True:
            wordlist_entry = input(
                f"{Color_Codes.BOLD}{Color_Codes.CYAN}Enter wordlist filename (one word per line): {Color_Codes.RESET}"
            ).strip()

            if not wordlist_entry:
                fuctions.print_message("warning", "Please enter a wordlist filename.")
                continue

            raw_wordlist = UserInput.load_text_file(wordlist_entry, "wordlist file")
            if raw_wordlist is not None:
                unique_words = []
                seen_words = set()

                # Keep only clean lowercase alphabetic words without duplicates
                for line in raw_wordlist.splitlines():
                    cleaned_word = line.strip().lower()
                    if cleaned_word and cleaned_word.isalpha() and cleaned_word not in seen_words:
                        seen_words.add(cleaned_word)
                        unique_words.append(cleaned_word)

                if unique_words:
                    fuctions.print_message("info", f"Loaded {len(unique_words)} unique candidate keywords.")
                    return unique_words

                fuctions.print_message(
                    "warning",
                    "No valid alphabetic words found in that wordlist. Try another file."
                )


class Main_Process:
    """Main execution container for the Vigenere Cipher wordlist cracker."""

    # Default sample ciphertext from original script
    DEFAULT_CIPHERTEXT = (
        "g fmnc wms bgblr rpylqjyrc gr zw fylb. rfyrq ufyr amknsrcpq ypc dmp. "
        "bmgle gr gl zw fylb gq glcddgagclr ylb rfyr'q ufw rfgq rcvr gq qm jmle. "
        "sqgle qrpgle.kyicrpylq() gq pcamkkclbcb. lmu ynnjw ml rfc spj. "
    )

    # Number of highest-scoring matches to display on screen
    TOP_MATCH_LIMIT = 5

    @staticmethod
    def display_top_matches(top_matches):
        """
        Print the top-scoring decoded candidates in a readable multi-line layout.

        Args:
            top_matches (list[dict]): Ranked match dictionaries.
        """
        fuctions.print_ascii_banner("Top Decoded Candidates")

        for rank, match in enumerate(top_matches, start=1):
            print(f"{Color_Codes.BOLD}{Color_Codes.PURPLE}-----------------------------------------------------------------{Color_Codes.RESET}")
            print(f"{Color_Codes.BOLD}{Color_Codes.GREEN}[+] Rank #{rank} | Keyword: '{match['keyword']}' | Score: {match['score']}{Color_Codes.RESET}")
            print(f"{Color_Codes.BOLD}{Color_Codes.YELLOW}    Plaintext: {Color_Codes.RESET}{match['plaintext']}")

        print(f"{Color_Codes.BOLD}{Color_Codes.PURPLE}-----------------------------------------------------------------{Color_Codes.RESET}")

    @staticmethod
    def run():
        """Main execution entry point."""
        # Clear the terminal screen based on the operating system
        Imports.os.system("cls" if Imports.os.name == "nt" else "clear")

        # Display the startup logo and banner
        logo.print_logo()
        fuctions.print_ascii_banner("Vigenere Wordlist Cracker")

        fuctions.print_message(
            "warning",
            "Place your ciphertext file and wordlist file in the current directory or script folder!"
        )

        ciphertext = UserInput.get_ciphertext(Main_Process.DEFAULT_CIPHERTEXT)
        word_list = UserInput.get_wordlist()

        fuctions.print_message("info", f"Ciphertext length: {len(ciphertext)} characters")
        fuctions.print_message("status", "Testing wordlist keywords and scoring results...")

        top_matches = Cipher_Tools.crack_with_wordlist(
            ciphertext,
            word_list,
            top_results=Main_Process.TOP_MATCH_LIMIT
        )

        Main_Process.display_top_matches(top_matches)

        # Display the ending banner
        fuctions.print_ascii_banner("Vigenere Cipher Complete")


# Run main only when the file is executed directly rather than imported
if __name__ == "__main__":
    Main_Process.run()
