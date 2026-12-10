#!/usr/bin/env python

# ==============================================================================
# Date:         2024-04-15
# Script Name:  number_guesser.py
# Author:       omegazyph
# Updated:      2026-12-10
# Description:  Interactive multi-player number guessing game in the terminal
#               with range selection, high/low hints, winner detection,
#               persistent win tracking, and omegazyph terminal styling.
# ==============================================================================


class Imports:
    """Container for standard library imports."""

    # Import json for saving and loading persistent player win records
    import json

    # Import os for resolving file paths in the script directory
    import os

    # Import random for generating the secret target number
    import random

    # Import sys for clean terminal exit and stdout flushing
    import sys

    # Import time for character delays during typewriter terminal output
    import time


class Color_Codes:
    """Define bold and 24-bit ANSI escape sequences for colored terminal output."""

    BLUE = "\033[1;34m"
    BOLD = "\033[1m"
    CYAN = "\033[1;36m"
    GREEN = "\033[1;32m"
    MAGENTA = "\033[38;2;255;0;144m"
    PURPLE = "\033[1;35m"
    RED = "\033[1;31m"
    RESET = "\033[0m"
    YELLOW = "\033[1;33m"


class Banners:
    """Container for startup logos and game banners."""

    # Store the custom ASCII logo for terminal display
    OMEGAZYPH_LOGO = r"""
       ___  __  __ _____ ____    _   ______     ______  _   _
      / _ \|  \/  | ____/ ___|  / \  |__  /\ \ / /  _ \| | | |
     | | | | |\/| |  _|| |  _  / _ \   / /  \ V /| |_) | |_| |
     | |_| | |  | | |__| |_| |/ ___ \ / /_   | | |  __/|  _  |
      \___/|_|  |_|_____\____/_/   \_/____|  |_| |_|   |_| |_|
                            OMEGAZYPH
    """

    # Store the Number Guesser ASCII title banner
    GAME_TITLE = r"""
    ====================================================================
     _   _ _   _ __  __ ____  _____ ____     ____ _   _ _____ ____  ____  _____ ____
    | \ | | | | |  \/  | __ )| ____|  _ \   / ___| | | | ____/ ___|/ ___|| ____|  _ \
    |  \| | | | | |\/| |  _ \|  _| | |_) | | |  _| | | |  _| \___ \\___ \|  _| | |_) |
    | |\  | |_| | |  | | |_) | |___|  _ <  | |_| | |_| | |___ ___) |___) | |___|  _ <
    |_| \_|\___/|_|  |_|____/|_____|_| \_\  \____|\___/|_____|____/|____/|_____|_| \_\
    ====================================================================
    """

    @staticmethod
    def print_logo(logo_text=OMEGAZYPH_LOGO, color=Color_Codes.PURPLE):
        """Print the startup logo line by line using colored typing output."""
        for line in logo_text.splitlines():
            if line:
                Terminal_UI.print_color(f"{Color_Codes.BOLD}{color}{line}{Color_Codes.RESET}")

    @staticmethod
    def print_title_banner():
        """Print the Number Guesser ASCII title banner."""
        for line in Banners.GAME_TITLE.splitlines():
            if line:
                Terminal_UI.print_color(f"{Color_Codes.BOLD}{Color_Codes.GREEN}{line}{Color_Codes.RESET}")


class Terminal_UI:
    """Container for terminal output, banners, and status messages."""

    @staticmethod
    def print_color(text, color=Color_Codes.CYAN):
        """Print text one character at a time with a short delay for a typing effect."""
        Imports.sys.stdout.write(color)
        for character in text:
            Imports.sys.stdout.write(character)
            Imports.sys.stdout.flush()
            Imports.time.sleep(0.008)
        print(Color_Codes.RESET)

    @staticmethod
    def print_section_banner(banner_title="Number Guesser"):
        """Print a dynamically centered section banner."""
        total_width = 65
        title_length = len(banner_title)
        padding = max(0, (total_width - title_length) // 2)
        leading_spaces = " " * padding
        border_line = "=" * total_width

        Terminal_UI.print_color(f"{Color_Codes.PURPLE}{border_line}{Color_Codes.RESET}")
        Terminal_UI.print_color(
            f"{Color_Codes.BOLD}{Color_Codes.BLUE}{leading_spaces}{banner_title}{Color_Codes.RESET}"
        )
        Terminal_UI.print_color(f"{Color_Codes.PURPLE}{border_line}{Color_Codes.RESET}")

    @staticmethod
    def print_message(message_type, message_text=""):
        """Print a prefixed, color-coded status message."""
        if message_type == "error":
            Terminal_UI.print_color(f"{Color_Codes.BOLD}{Color_Codes.RED}[X] {message_text}{Color_Codes.RESET}")
        elif message_type == "info":
            Terminal_UI.print_color(f"{Color_Codes.BOLD}{Color_Codes.BLUE}[*] {message_text}{Color_Codes.RESET}")
        elif message_type == "status":
            Terminal_UI.print_color(f"{Color_Codes.BOLD}{Color_Codes.MAGENTA}[~] {message_text}{Color_Codes.RESET}")
        elif message_type == "success":
            Terminal_UI.print_color(f"{Color_Codes.BOLD}{Color_Codes.GREEN}[+] {message_text}{Color_Codes.RESET}")
        elif message_type == "warning":
            Terminal_UI.print_color(f"{Color_Codes.BOLD}{Color_Codes.YELLOW}[!] {message_text}{Color_Codes.RESET}")
        else:
            print(message_text)


class Score_Store:
    """Handles saving and loading player win counts across sessions."""

    DEFAULT_FILENAME = "number_guesser_scores.json"

    def __init__(self, file_path=DEFAULT_FILENAME):
        # Resolve path in the same directory as this script
        script_directory = Imports.os.path.dirname(Imports.os.path.abspath(__file__))
        self.file_path = Imports.os.path.join(script_directory, file_path)

    def load_all_scores(self):
        """Load saved player score records from disk, returning an empty dictionary if missing."""
        if not Imports.os.path.exists(self.file_path):
            return {}

        try:
            with open(self.file_path, "r", encoding="utf-8") as file_handle:
                loaded_data = Imports.json.load(file_handle)
            if isinstance(loaded_data, dict):
                return loaded_data
            return {}
        except (OSError, Imports.json.JSONDecodeError) as read_error:
            Terminal_UI.print_message("warning", f"Could not read saved scores: {read_error}")
            return {}

    def record_win(self, player_name):
        """Increment and persist a player's total win count."""
        all_scores = self.load_all_scores()
        lookup_key = player_name.strip().lower()
        existing_entry = all_scores.get(lookup_key, {})
        current_wins = existing_entry.get("wins", 0)
        if not isinstance(current_wins, int):
            current_wins = 0

        all_scores[lookup_key] = {
            "name": player_name.strip(),
            "wins": current_wins + 1
        }

        try:
            with open(self.file_path, "w", encoding="utf-8") as file_handle:
                Imports.json.dump(all_scores, file_handle, indent=2)
        except OSError as write_error:
            Terminal_UI.print_message("warning", f"Could not save score to disk: {write_error}")

    def display_scoreboard(self):
        """Display saved win counts for all players if any records exist."""
        all_scores = self.load_all_scores()
        if not all_scores:
            return

        Terminal_UI.print_section_banner("Saved Scoreboard")
        for record in all_scores.values():
            if isinstance(record, dict):
                player_label = record.get("name", "Unknown")
                wins_count = record.get("wins", 0)
                Terminal_UI.print_message("info", f"{player_label}: {wins_count} win(s)")


class Input_Handler:
    """Container for validated player prompts."""

    @staticmethod
    def prompt_player_names():
        """Prompt for one or more comma-separated player names."""
        while True:
            raw_names = input(
                f"{Color_Codes.BOLD}{Color_Codes.CYAN}"
                f"Enter player names (comma-separated, e.g. Thuy, Joe, Diya): "
                f"{Color_Codes.RESET}"
            ).strip()
            cleaned_names = [name.strip() for name in raw_names.split(",") if name.strip()]
            if cleaned_names:
                return cleaned_names
            Terminal_UI.print_message("warning", "Please enter at least one valid player name.")

    @staticmethod
    def prompt_integer_in_range(prompt_label, minimum_value, maximum_value):
        """Prompt for an integer within [minimum_value, maximum_value] inclusive."""
        while True:
            raw_input = input(
                f"{Color_Codes.BOLD}{Color_Codes.CYAN}"
                f"{prompt_label} ({minimum_value}-{maximum_value}): "
                f"{Color_Codes.RESET}"
            ).strip()
            try:
                parsed_number = int(raw_input)
                if minimum_value <= parsed_number <= maximum_value:
                    return parsed_number
                Terminal_UI.print_message(
                    "warning",
                    f"Enter a number between {minimum_value} and {maximum_value}."
                )
            except ValueError:
                Terminal_UI.print_message("warning", "Invalid input. Please enter a whole number.")

    @staticmethod
    def prompt_upper_bound():
        """Prompt for the maximum secret number (defaults to 10)."""
        while True:
            raw_input = input(
                f"{Color_Codes.BOLD}{Color_Codes.CYAN}"
                f"Enter maximum secret number (press Enter for 10): "
                f"{Color_Codes.RESET}"
            ).strip()
            if not raw_input:
                return 10
            try:
                parsed_max = int(raw_input)
                if parsed_max >= 2:
                    return parsed_max
                Terminal_UI.print_message("warning", "Maximum number must be at least 2.")
            except ValueError:
                Terminal_UI.print_message("warning", "Invalid input. Please enter a whole number.")

    @staticmethod
    def prompt_yes_no(prompt_label):
        """Prompt for a yes or no response and return True for yes, False for no."""
        while True:
            choice = input(
                f"{Color_Codes.BOLD}{Color_Codes.CYAN}{prompt_label} (y/n): {Color_Codes.RESET}"
            ).strip().lower()
            if choice in ("y", "yes"):
                return True
            if choice in ("n", "no"):
                return False
            Terminal_UI.print_message("warning", "Please enter 'y' for yes or 'n' for no.")


class Number_Guesser:
    """Manages player guesses, secret number generation, and round outcomes."""

    def __init__(self, player_names, minimum_number=1, maximum_number=10):
        self.minimum_number = minimum_number
        self.maximum_number = maximum_number
        self.secret_number = Imports.random.randint(self.minimum_number, self.maximum_number)
        self.player_guesses = {}
        self.reset_guesses(player_names)

    def reset_guesses(self, player_names):
        """Initialize or reset guesses for each player to None (not yet guessed)."""
        self.player_guesses = {}
        for player_name in player_names:
            self.player_guesses[player_name] = None

    def pick_new_secret_number(self):
        """Generate a new secret number within the configured range."""
        self.secret_number = Imports.random.randint(self.minimum_number, self.maximum_number)

    def add_player_guess(self, player_name, guess_value):
        """Update the guess for a player if they belong to the current game."""
        if player_name in self.player_guesses:
            self.player_guesses[player_name] = guess_value
        else:
            Terminal_UI.print_message(
                "error",
                f"'{player_name}' is not in the current game."
            )

    def print_guesses(self):
        """Print each player's current guess and whether it was too low, too high, or exact."""
        Terminal_UI.print_section_banner("Round Guesses")
        for player_name, guess_value in self.player_guesses.items():
            if guess_value is None:
                Terminal_UI.print_message("status", f"{player_name} still needs to guess.")
            elif guess_value < self.secret_number:
                Terminal_UI.print_message("warning", f"{player_name} guessed {guess_value} (Too low).")
            elif guess_value > self.secret_number:
                Terminal_UI.print_message("warning", f"{player_name} guessed {guess_value} (Too high).")
            else:
                Terminal_UI.print_message("success", f"{player_name} guessed {guess_value} (Exact match!).")

    def print_answer(self):
        """Print the secret number to the terminal."""
        Terminal_UI.print_message("info", f"{self.secret_number} is the secret number.")

    def find_exact_winners(self):
        """Return a list of player names who guessed the exact secret number."""
        exact_winners = []
        for player_name, guess_value in self.player_guesses.items():
            if guess_value == self.secret_number:
                exact_winners.append(player_name)
        return exact_winners

    def find_closest_players(self):
        """Return a list of player names with the smallest distance to the secret number."""
        valid_entries = [
            (player_name, abs(guess_value - self.secret_number))
            for player_name, guess_value in self.player_guesses.items()
            if guess_value is not None
        ]
        if not valid_entries:
            return []

        smallest_distance = min(distance for _, distance in valid_entries)
        return [
            player_name
            for player_name, distance in valid_entries
            if distance == smallest_distance
        ]


def run_game():
    """Run an interactive multi-player Number Guesser session."""
    # Clear the terminal screen based on the operating system
    Imports.os.system("cls" if Imports.os.name == "nt" else "clear")

    Banners.print_logo()
    Banners.print_title_banner()
    Terminal_UI.print_section_banner("Game Setup")

    score_store = Score_Store()
    score_store.display_scoreboard()

    player_names = Input_Handler.prompt_player_names()
    maximum_number = Input_Handler.prompt_upper_bound()
    game_engine = Number_Guesser(
        player_names=player_names,
        minimum_number=1,
        maximum_number=maximum_number
    )

    round_number = 1
    while True:
        Terminal_UI.print_section_banner(f"Round {round_number} (1 to {maximum_number})")
        game_engine.reset_guesses(player_names)
        game_engine.pick_new_secret_number()

        for player_name in player_names:
            guess_value = Input_Handler.prompt_integer_in_range(
                prompt_label=f"{player_name}, enter your guess",
                minimum_value=1,
                maximum_value=maximum_number
            )
            game_engine.add_player_guess(player_name, guess_value)

        game_engine.print_guesses()
        game_engine.print_answer()

        exact_winners = game_engine.find_exact_winners()
        if exact_winners:
            winner_list = ", ".join(exact_winners)
            Terminal_UI.print_message("success", f"Exact winner(s): {winner_list}!")
            for winner_name in exact_winners:
                score_store.record_win(winner_name)
        else:
            closest_players = game_engine.find_closest_players()
            if closest_players:
                closest_list = ", ".join(closest_players)
                Terminal_UI.print_message(
                    "status",
                    f"No exact match. Closest guess: {closest_list}."
                )

        round_number += 1
        if not Input_Handler.prompt_yes_no("Play another round?"):
            break

    score_store.display_scoreboard()
    Terminal_UI.print_message("success", "Thanks for playing Number Guesser!")


if __name__ == "__main__":
    try:
        run_game()
    except KeyboardInterrupt:
        print()
        Terminal_UI.print_message("warning", "Game interrupted by user. Exiting cleanly.")
    finally:
        Imports.sys.exit(0)
