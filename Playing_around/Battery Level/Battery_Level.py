#!/usr/bin/env python
# ======================================================================================
# Date:             2024-05-01
# Script Name:      Battery_Level.py
# Author:           omegazyph
# Updated:          2026-11-28
# Description:      This program checks the battery level entered by the user and
#                   provides a corresponding status message using a tier lookup loop.
# ======================================================================================


# region --- Imports ---
# Import operating system interface helpers for clearing the terminal screen
import os

# Import standard output and flush controls for character-by-character output
import sys

# Import time utilities for character delays during typewriter printing
import time

# endregion

# region --- ANSI Color Codes ---
# Define bold ANSI escape sequences for colored terminal output
BLUE = "\033[1;34m"
BOLD = "\033[1m"
CYAN = "\033[1;36m" # default color
GREEN = "\033[1;32m"
MAGENTA = "\033[38;2;255;0;144m"
PURPLE = "\033[1;35m"
RED = "\033[1;31m"
RESET = "\033[0m"
YELLOW = "\033[1;33m"
# endregion

# region --- Logo & UI Functions ---
# Store your custom ASCII logo here so it can be printed cleanly at startup
OMEGAZYPH_LOGO = r"""
   ___  __  __ _____ ____    _   ______     ______  _   _
  / _ \|  \/  | ____/ ___|  / \  |__  /\ \ / /  _ \| | | |
 | | | | |\/| |  _|| |  _  / _ \   / /  \ V /| |_) | |_| |
 | |_| | |  | | |__| |_| |/ ___ \ / /_   | | |  __/|  _  |
  \___/|_|  |_|_____\____/_/   \_/____|  |_| |_|   |_| |_|
                        OMEGAZYPH
"""


def print_logo(logo_text=OMEGAZYPH_LOGO, color=PURPLE):
    """Print the startup logo using the typing effect and color formatting."""
    # Print each line of the logo so multi-line ASCII art renders cleanly
    for line in logo_text.splitlines():
        if line:
            print_color(f"{BOLD}{color}{line}{RESET}")


def print_color(text, color=CYAN):
    """Print text one character at a time with a short delay for a typing effect."""
    # Apply the selected ANSI color before writing characters
    sys.stdout.write(color)
    # Write each character and flush stdout immediately so delays appear live
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(0.01)
    # Reset text attributes and end the line
    print(RESET)


def print_ascii_banner(banner_title="Default Title Starting"):
    """Print a dynamically centered ASCII banner."""
    # Set the total character width for the banner border
    total_width = 65
    # Calculate leading spaces needed to center the title inside the banner width
    title_length = len(banner_title)
    padding = (total_width - title_length) // 2

    # Generate the exact amount of leading spaces for centering
    spaces = " " * padding

    # Build the horizontal border line
    separator_line = "=" * total_width

    # Print the top border, centered title, and bottom border using the typing effect
    print_color(f"{PURPLE}{separator_line}{RESET}")
    print_color(f"{BOLD}{BLUE}{spaces}{banner_title}{RESET}")
    print_color(f"{PURPLE}{separator_line}{RESET}")


def print_message(message_type, message_text=""):
    """Unified message printing function using ANSI color formatting."""
    # Choose the prefix marker and ANSI color based on the message type
    if message_type == "error":
        print_color(f"{BOLD}{RED}[X] {message_text}{RESET}")
    elif message_type == "info":
        print_color(f"{BOLD}{BLUE}[*] {message_text}{RESET}")
    elif message_type == "status":
        print_color(f"{BOLD}{MAGENTA}[~] {message_text}{RESET}")
    elif message_type == "success":
        print_color(f"{BOLD}{GREEN}[+] {message_text}{RESET}")
    elif message_type == "warning":
        print_color(f"{BOLD}{YELLOW}[!] {message_text}{RESET}")
    else:
        # Print plain text when the message type does not match a known category
        print(message_text)
# endregion

# region --- Main Process ---


def main():
    """Main execution entry point."""
    # Clear the terminal screen based on the operating system
    os.system("cls" if os.name == "nt" else "clear")

    # Display startup branding and section banner
    print_logo()
    print_ascii_banner("Battery Level")

    # Define ordered upper-bound tiers: (maximum_percentage, message_type, status_text)
    battery_tiers = [
        (5, "error", "The battery is dead. Please charge it."),
        (15, "warning", "You have almost a dead battery. You can charge it."),
        (25, "warning", "Your battery is really low. Charge it."),
        (45, "status", "You have a medium battery. I recommend you charge it."),
        (60, "status", "Your battery is good, but don't use it too much!"),
        (80, "success", "Your battery is great. Use it!"),
        (100, "success", "Your battery is full."),
    ]

    try:
        # Prompt the user for a whole-number battery percentage
        user_input = int(input("Enter the percentage of the battery (0-100):\n>> "))

        # Reject numbers outside the valid 0 to 100 range before matching tiers
        if user_input < 0 or user_input > 100:
            print_message(
                "error",
                f"Invalid percentage ({user_input}%). Please enter a value from 0 to 100."
            )
        else:
            # Find the first tier whose upper bound covers the entered percentage
            for maximum_percentage, message_type, status_text in battery_tiers:
                if user_input <= maximum_percentage:
                    print_message(message_type, f"{user_input}% - {status_text}")
                    break

    except ValueError as error:
        print_message("error", f"Whole numbers only please: {error}")

    print_ascii_banner("Thanks for using this program")
# endregion


# Run main only when the file is executed directly rather than imported
if __name__ == "__main__":
    main()