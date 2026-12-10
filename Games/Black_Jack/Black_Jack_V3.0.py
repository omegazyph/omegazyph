#!/usr/bin/env python

# ==============================================================================
# Date:         2026-12-10
# Script Name:  Black_Jack.py
# Author:       omegazyph
# Updated:      2026-12-10
# Description:  Interactive terminal Blackjack game with ASCII cards,
#               betting, multi-round balance tracking, persistent player
#               balances across sessions, and omegazyph terminal styling.
# ==============================================================================


class Imports:
    """Container for standard library imports."""

    # Import json for saving and loading persistent player balances
    import json

    # Import os for checking whether the balance storage file exists
    import os

    # Import random for shuffling deck cards
    import random

    # Import sys for clean application exit handling and stdout flushing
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
    """Container for startup logos, section banners, and ASCII card art."""

    # Store the custom ASCII logo for terminal display
    OMEGAZYPH_LOGO = r"""
       ___  __  __ _____ ____    _   ______     ______  _   _
      / _ \|  \/  | ____/ ___|  / \  |__  /\ \ / /  _ \| | | |
     | | | | |\/| |  _|| |  _  / _ \   / /  \ V /| |_) | |_| |
     | |_| | |  | | |__| |_| |/ ___ \ / /_   | | |  __/|  _  |
      \___/|_|  |_|_____\____/_/   \_/____|  |_| |_|   |_| |_|
                            OMEGAZYPH
    """

    # Store the Blackjack ASCII banner title
    BLACKJACK_TITLE = r"""
    ====================================================================
    BBBBB   L       A      CCCC   K   K      JJJJJ   A     CCCC  K   K
    B   B   L      A A    C       K  K         J    A A   C      K  K
    BBBB    L     AAAAA   C       KKK          J   AAAAA  C      KKK
    B   B   L     A   A   C       K  K    J    J   A   A  C      K  K
    BBBBB   LLLL  A   A   CCCC    K   K    JJJJ    A   A   CCCC  K   K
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
        """Print the Blackjack ASCII title banner."""
        for line in Banners.BLACKJACK_TITLE.splitlines():
            if line:
                Terminal_UI.print_color(f"{Color_Codes.BOLD}{Color_Codes.GREEN}{line}{Color_Codes.RESET}")

    @staticmethod
    def render_cards(card_list, hide_second_card=False):
        """
        Render one or more playing cards side by side in ASCII boxes.

        Args:
            card_list (list[Card]): Cards to render.
            hide_second_card (bool): Mask the second card when showing dealer's upcard.

        Returns:
            str: Multi-line ASCII card display string.
        """
        if not card_list:
            return ""

        rendered_rows = ["", "", "", "", "", "", ""]

        for index, card in enumerate(card_list):
            if hide_second_card and index == 1:
                rank_label = "??"
                suit_symbol = "?"
            else:
                rank_label = card.rank
                suit_symbol = card.suit_symbol

            single_card_lines = [
                "+-------+",
                f"| {rank_label:<2}    |",
                "|       |",
                f"|   {suit_symbol}   |",
                "|       |",
                f"|    {rank_label:>2} |",
                "+-------+"
            ]

            for row_index in range(7):
                spacer = "   " if index > 0 else ""
                rendered_rows[row_index] += spacer + single_card_lines[row_index]

        return "\n".join(rendered_rows)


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
    def print_section_banner(banner_title="Blackjack Section"):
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


class Balance_Store:
    """Handles saving and loading player balances so winnings persist across sessions."""

    DEFAULT_FILENAME = "blackjack_balances.json"

    def __init__(self, file_path=DEFAULT_FILENAME):
        # Resolve path in the same directory as this script so it stays consistent
        script_directory = Imports.os.path.dirname(Imports.os.path.abspath(__file__))
        self.file_path = Imports.os.path.join(script_directory, file_path)

    def load_all_records(self):
        """Load saved player balance records from disk, returning an empty dictionary if missing."""
        if not Imports.os.path.exists(self.file_path):
            return {}

        try:
            with open(self.file_path, "r", encoding="utf-8") as file_handle:
                loaded_data = Imports.json.load(file_handle)
            if isinstance(loaded_data, dict):
                return loaded_data
            return {}
        except (OSError, Imports.json.JSONDecodeError) as read_error:
            Terminal_UI.print_message("warning", f"Could not read saved balances: {read_error}")
            return {}

    def get_player_record(self, player_name):
        """Return a saved balance record for player_name if present, otherwise None."""
        all_records = self.load_all_records()
        lookup_key = player_name.strip().lower()
        for saved_record in all_records.values():
            if isinstance(saved_record, dict):
                saved_key = str(saved_record.get("name", "")).strip().lower()
                if saved_key == lookup_key:
                    return saved_record
        return None

    def save_player_record(self, player_name, current_balance, initial_deposit):
        """Persist a player's current balance and cumulative deposit baseline."""
        all_records = self.load_all_records()
        lookup_key = player_name.strip().lower()

        existing_record = all_records.get(lookup_key, {})
        previous_baseline = existing_record.get("baseline_balance", initial_deposit)
        if not isinstance(previous_baseline, int):
            previous_baseline = initial_deposit

        all_records[lookup_key] = {
            "name": player_name,
            "balance": int(current_balance),
            "baseline_balance": int(previous_baseline)
        }

        try:
            with open(self.file_path, "w", encoding="utf-8") as file_handle:
                Imports.json.dump(all_records, file_handle, indent=2)
        except OSError as write_error:
            Terminal_UI.print_message("warning", f"Could not save balance to disk: {write_error}")


class Input_Handler:
    """Container for validated player prompts."""

    @staticmethod
    def prompt_player_name():
        """Prompt for a non-empty player name."""
        while True:
            name_value = input(
                f"{Color_Codes.BOLD}{Color_Codes.CYAN}Enter your name: {Color_Codes.RESET}"
            ).strip()
            if name_value:
                return name_value
            Terminal_UI.print_message("warning", "Name cannot be empty. Please try again.")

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

    @staticmethod
    def prompt_positive_integer(prompt_label, max_allowed=None):
        """
        Prompt for a positive integer, optionally capped by a maximum balance.

        Args:
            prompt_label (str): Label shown to the user.
            max_allowed (int | None): Optional upper bound.

        Returns:
            int: Validated positive integer.
        """
        while True:
            raw_value = input(
                f"{Color_Codes.BOLD}{Color_Codes.CYAN}{prompt_label}: {Color_Codes.RESET}"
            ).strip()
            try:
                parsed_value = int(raw_value)
                if parsed_value <= 0:
                    Terminal_UI.print_message("warning", "Enter a whole number greater than zero.")
                    continue
                if max_allowed is not None and parsed_value > max_allowed:
                    Terminal_UI.print_message(
                        "warning",
                        f"Amount cannot exceed current balance (${max_allowed})."
                    )
                    continue
                return parsed_value
            except ValueError:
                Terminal_UI.print_message("warning", "Invalid input. Please enter a whole number.")

    @staticmethod
    def prompt_action():
        """Prompt player to hit or stand."""
        while True:
            choice = input(
                f"{Color_Codes.BOLD}{Color_Codes.CYAN}Hit or Stand? (h/s): {Color_Codes.RESET}"
            ).strip().lower()
            if choice in ("h", "hit"):
                return "hit"
            if choice in ("s", "stand"):
                return "stand"
            Terminal_UI.print_message("warning", "Invalid choice. Enter 'h' to hit or 's' to stand.")


class Card:
    """Represents a single playing card."""

    def __init__(self, rank, suit_name, suit_symbol):
        self.rank = rank
        self.suit_name = suit_name
        self.suit_symbol = suit_symbol

    def __str__(self):
        return f"{self.rank} of {self.suit_name}"


class Deck:
    """Represents a shuffled 52-card deck with automatic replenishment."""

    RANKS = ("2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A")
    SUITS = (
        ("Hearts", "H"),
        ("Diamonds", "D"),
        ("Clubs", "C"),
        ("Spades", "S")
    )

    def __init__(self):
        self.cards = []
        self.reset_and_shuffle()

    def reset_and_shuffle(self):
        """Build a fresh 52-card deck and shuffle it."""
        self.cards = [
            Card(rank=rank, suit_name=suit_name, suit_symbol=suit_symbol)
            for suit_name, suit_symbol in Deck.SUITS
            for rank in Deck.RANKS
        ]
        Imports.random.shuffle(self.cards)

    def draw_card(self):
        """Draw one card from the deck, reshuffling a fresh deck if empty."""
        if not self.cards:
            Terminal_UI.print_message("status", "Deck empty. Shuffling a fresh 52-card deck...")
            self.reset_and_shuffle()
        return self.cards.pop()


class Hand:
    """Represents a collection of cards held by a player or dealer."""

    def __init__(self):
        self.cards = []
        self.clear()

    def clear(self):
        """Remove all cards from the hand."""
        self.cards = []

    def add_card(self, card):
        """Add a Card object to the hand."""
        self.cards.append(card)

    def calculate_value(self):
        """Calculate total hand value, adjusting Aces from 11 to 1 when needed."""
        total_value = 0
        ace_count = 0

        for card in self.cards:
            if card.rank.isdigit():
                total_value += int(card.rank)
            elif card.rank in ("J", "Q", "K"):
                total_value += 10
            else:
                ace_count += 1
                total_value += 11

        while total_value > 21 and ace_count > 0:
            total_value -= 10
            ace_count -= 1

        return total_value

    def is_bust(self):
        """Return True if the hand value exceeds 21."""
        return self.calculate_value() > 21

    def is_natural_blackjack(self):
        """Return True if the initial two cards equal 21."""
        return len(self.cards) == 2 and self.calculate_value() == 21


class Player:
    """Represents a human player with a name, balance, baseline, and hand."""

    def __init__(self, name, balance, baseline_balance=None):
        self.name = name
        self.balance = balance
        self.baseline_balance = balance if baseline_balance is None else baseline_balance
        self.hand = Hand()


class Dealer:
    """Represents the house dealer."""

    def __init__(self):
        self.hand = Hand()


class Blackjack_Game:
    """Main controller for running multi-round Blackjack games with saved balances."""


    # Clear the terminal screen based on the operating system
    Imports.os.system("cls" if Imports.os.name == "nt" else "clear")
    
    def __init__(self):
        self.deck = Deck()
        self.dealer = Dealer()
        self.balance_store = Balance_Store()
        self.active_player = None

    def persist_active_player(self):
        """Save the active player's balance so winnings stay when they leave."""
        if self.active_player is not None:
            self.balance_store.save_player_record(
                player_name=self.active_player.name,
                current_balance=self.active_player.balance,
                initial_deposit=self.active_player.baseline_balance
            )

    def setup_player(self):
        """Load an existing player's saved winnings or create a new starting balance."""
        player_name = Input_Handler.prompt_player_name()
        saved_record = self.balance_store.get_player_record(player_name)

        if saved_record is not None:
            saved_balance = int(saved_record.get("balance", 0))
            saved_baseline = int(saved_record.get("baseline_balance", saved_balance))
            Terminal_UI.print_message(
                "info",
                f"Found saved balance for {player_name}: ${saved_balance} "
                f"(Baseline: ${saved_baseline})."
            )

            if saved_balance > 0 and Input_Handler.prompt_yes_no("Continue with your saved balance?"):
                return Player(
                    name=player_name,
                    balance=saved_balance,
                    baseline_balance=saved_baseline
                )

            Terminal_UI.print_message("status", "Starting a fresh bankroll for this session.")
            fresh_deposit = Input_Handler.prompt_positive_integer("Enter starting balance")
            new_baseline = saved_balance + fresh_deposit if saved_balance > 0 else fresh_deposit
            return Player(
                name=player_name,
                balance=fresh_deposit,
                baseline_balance=new_baseline
            )

        starting_balance = Input_Handler.prompt_positive_integer("Enter starting balance")
        return Player(
            name=player_name,
            balance=starting_balance,
            baseline_balance=starting_balance
        )

    def deal_initial_hands(self, player):
        """Deal two cards each to the player and dealer."""
        player.hand.clear()
        self.dealer.hand.clear()

        for _ in range(2):
            player.hand.add_card(self.deck.draw_card())
            self.dealer.hand.add_card(self.deck.draw_card())

    def show_table(self, player, hide_dealer_second=True):
        """Display the dealer's cards and the player's cards and score."""
        print()
        if hide_dealer_second:
            Terminal_UI.print_message("info", "Dealer's Hand (one card hidden):")
            print(Banners.render_cards(self.dealer.hand.cards, hide_second_card=True))
        else:
            dealer_total = self.dealer.hand.calculate_value()
            Terminal_UI.print_message("info", f"Dealer's Hand (Total: {dealer_total}):")
            print(Banners.render_cards(self.dealer.hand.cards, hide_second_card=False))

        player_total = player.hand.calculate_value()
        Terminal_UI.print_message("info", f"{player.name}'s Hand (Total: {player_total}):")
        print(Banners.render_cards(player.hand.cards, hide_second_card=False))

    def run_player_turn(self, player):
        """Handle player hit and stand decisions; return False if player busts."""
        while True:
            if player.hand.calculate_value() == 21:
                Terminal_UI.print_message("success", "Hand is at 21. Standing automatically.")
                return True

            action = Input_Handler.prompt_action()
            if action == "hit":
                drawn_card = self.deck.draw_card()
                player.hand.add_card(drawn_card)
                new_total = player.hand.calculate_value()
                Terminal_UI.print_message("info", f"{player.name} drew {drawn_card} (Total: {new_total}).")
                print(Banners.render_cards(player.hand.cards, hide_second_card=False))

                if player.hand.is_bust():
                    Terminal_UI.print_message("error", f"{player.name} busted with {new_total}! Dealer wins.")
                    return False
            else:
                Terminal_UI.print_message("status", f"{player.name} stands at {player.hand.calculate_value()}.")
                return True

    def run_dealer_turn(self):
        """Dealer draws until reaching at least 17; return False if dealer busts."""
        Terminal_UI.print_section_banner("Dealer's Turn")
        print(Banners.render_cards(self.dealer.hand.cards, hide_second_card=False))
        Terminal_UI.print_message("info", f"Dealer reveals {self.dealer.hand.calculate_value()}.")

        while self.dealer.hand.calculate_value() < 17:
            Imports.time.sleep(0.5)
            drawn_card = self.deck.draw_card()
            self.dealer.hand.add_card(drawn_card)
            dealer_total = self.dealer.hand.calculate_value()
            Terminal_UI.print_message("info", f"Dealer drew {drawn_card} (Total: {dealer_total}).")
            print(Banners.render_cards(self.dealer.hand.cards, hide_second_card=False))

            if self.dealer.hand.is_bust():
                Terminal_UI.print_message("success", f"Dealer busted with {dealer_total}!")
                return False

        Terminal_UI.print_message("status", f"Dealer stands with {self.dealer.hand.calculate_value()}.")
        return True

    def play_round(self, player):
        """Execute one full betting round of Blackjack and save balance changes."""
        Terminal_UI.print_message("info", f"Current Balance: ${player.balance}")
        bet_amount = Input_Handler.prompt_positive_integer("Place your bet", max_allowed=player.balance)
        player.balance -= bet_amount
        self.persist_active_player()

        self.deal_initial_hands(player)
        self.show_table(player, hide_dealer_second=True)

        if player.hand.is_natural_blackjack():
            payout = int(bet_amount * 2.5)
            player.balance += payout
            self.persist_active_player()
            Terminal_UI.print_message(
                "success",
                f"Natural Blackjack! {player.name} wins ${payout} (Balance: ${player.balance})."
            )
            return

        player_survived = self.run_player_turn(player)
        if not player_survived:
            self.persist_active_player()
            Terminal_UI.print_message("info", f"Remaining Balance: ${player.balance}")
            return

        dealer_survived = self.run_dealer_turn()
        if not dealer_survived:
            payout = bet_amount * 2
            player.balance += payout
            self.persist_active_player()
            Terminal_UI.print_message(
                "success",
                f"{player.name} wins ${payout}! (Balance: ${player.balance})."
            )
            return

        player_score = player.hand.calculate_value()
        dealer_score = self.dealer.hand.calculate_value()
        Terminal_UI.print_section_banner("Round Result")

        if player_score > dealer_score:
            payout = bet_amount * 2
            player.balance += payout
            self.persist_active_player()
            Terminal_UI.print_message(
                "success",
                f"{player.name} ({player_score}) beats Dealer ({dealer_score})! "
                f"Won ${payout} (Balance: ${player.balance})."
            )
        elif player_score < dealer_score:
            self.persist_active_player()
            Terminal_UI.print_message(
                "error",
                f"Dealer ({dealer_score}) beats {player.name} ({player_score}). "
                f"Balance: ${player.balance}."
            )
        else:
            player.balance += bet_amount
            self.persist_active_player()
            Terminal_UI.print_message(
                "warning",
                f"Push (tie at {player_score}). Bet of ${bet_amount} returned "
                f"(Balance: ${player.balance})."
            )

    def start(self):
        """Run the full Blackjack session."""
        Banners.print_logo()
        Banners.print_title_banner()
        Terminal_UI.print_section_banner("Table Setup")

        player = self.setup_player()
        self.active_player = player
        self.persist_active_player()

        round_number = 1
        while True:
            Terminal_UI.print_section_banner(f"Round {round_number}")
            self.play_round(player)
            self.persist_active_player()
            round_number += 1

            if player.balance <= 0:
                Terminal_UI.print_message("warning", f"{player.name} is out of funds!")
                break

            if not Input_Handler.prompt_yes_no("Play another round?"):
                break

        self.persist_active_player()
        net_change = player.balance - player.baseline_balance
        net_label = f"+${net_change}" if net_change >= 0 else f"-${abs(net_change)}"

        Terminal_UI.print_section_banner("Session Summary")
        Terminal_UI.print_message(
            "info",
            f"Player: {player.name} | Saved Balance: ${player.balance} | Net: {net_label}"
        )
        Terminal_UI.print_message("success", "Your winnings have been saved. Thanks for playing Blackjack!")


if __name__ == "__main__":
    game_session = None
    try:
        game_session = Blackjack_Game()
        game_session.start()
    except KeyboardInterrupt:
        print()
        if game_session is not None:
            game_session.persist_active_player()
        Terminal_UI.print_message("warning", "Game interrupted. Balance saved and exiting cleanly.")
    finally:
        Imports.sys.exit(0)
