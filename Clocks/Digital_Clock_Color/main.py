#!/usr/bin/env python

# ==========================================================================================
# Date:         2026-08-17
# Script Name:  main.py
# Author:       omegazyph
# Updated:      2026-11-30
# Description:  Displays a live digital clock in the terminal that rotates colors
#               every second until interrupted with Control + C.
# ==========================================================================================


class Imports:
    """Container for standard and third-party imports used by the digital clock."""

    # Import operating system interface helpers for clearing the terminal screen
    import os

    # Import standard output and flush controls for character-by-character output
    import sys

    # Import time utilities for second-by-second refresh delays and typing delays
    import time

    # Import datetime helpers to read the local timezone-aware current time
    from datetime import datetime, timezone


class Color_Codes:
    """Define ANSI escape sequences for colored terminal output."""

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
    """Container for terminal output, banner, status, and clock helpers."""

    # Ordered list of bold ANSI colors rotated each second based on epoch time
    CLOCK_COLORS = (
        Color_Codes.RED,
        Color_Codes.GREEN,
        Color_Codes.YELLOW,
        Color_Codes.CYAN,
        Color_Codes.MAGENTA,
        Color_Codes.BLUE,
        Color_Codes.PURPLE,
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
    def run_clock():
        """Update time every second and roll over the date automatically on a new day."""
        # Tuple of bold ANSI colors rotated each second based on epoch time
        clock_colors = (
            Color_Codes.RED,
            Color_Codes.GREEN,
            Color_Codes.YELLOW,
            Color_Codes.CYAN,
            Color_Codes.MAGENTA,
            Color_Codes.BLUE,
        )

        try:
            # Read the initial local date and time with timezone awareness
            initial_now = Imports.datetime.now(Imports.timezone.utc).astimezone()
            active_date = initial_now.strftime("%Y-%m-%d")
            initial_time = initial_now.strftime("%H:%M:%S")

            # Pick the starting color based on the current Unix epoch second
            initial_index = int(Imports.time.time()) % len(clock_colors)
            initial_color = clock_colors[initial_index]

            # Print the column header line and initial date/time line once
            header_line = "   DATE          time"
            print(f"{Color_Codes.BOLD}{initial_color}{header_line}{Color_Codes.RESET}")
            print(
                f"{Color_Codes.BOLD}{initial_color}{active_date}     {initial_time}{Color_Codes.RESET}",
                flush=True,
            )

            # Continuously update the time and roll over the date whenever the day changes
            while True:
                # Wait one second before checking the clock again
                Imports.time.sleep(1)

                # Read the updated local time with timezone awareness
                current_now = Imports.datetime.now(Imports.timezone.utc).astimezone()
                current_date = current_now.strftime("%Y-%m-%d")
                current_time = current_now.strftime("%H:%M:%S")

                # Pick a color index from the current Unix epoch second
                color_index = int(Imports.time.time()) % len(clock_colors)
                selected_color = clock_colors[color_index]

                # Update the date column if the calendar day has changed
                if current_date != active_date:
                    active_date = current_date
                    Imports.sys.stdout.write(
                        f"\033[1A\r{Color_Codes.BOLD}{selected_color}{active_date}     {current_time}{Color_Codes.RESET}\n"
                    )
                else:
                    # Otherwise move up one line and overwrite only the time column
                    Imports.sys.stdout.write(
                        f"\033[1A\033[16G{Color_Codes.BOLD}{selected_color}{current_time}{Color_Codes.RESET}\n"
                    )

                Imports.sys.stdout.flush()

        except KeyboardInterrupt:
            # Move to a new line on Control + C so the next prompt starts cleanly below
            print()


class Main_Process:
    """Main execution container for the digital clock script."""

    @staticmethod
    def main():
        """Main execution entry point."""
        # Clear the terminal screen based on the operating system
        Imports.os.system("cls" if Imports.os.name == "nt" else "clear")

        # Display startup branding and banner
        logo.print_logo()
        fuctions.print_ascii_banner("Digital Clock")

        # Inform the user how to exit the live loop cleanly
        fuctions.print_message("info", "Press Control + C to stop the clock.\n")

        # Run the live color-cycling digital clock
        fuctions.run_clock()

        # Display the closing banner after stopping
        fuctions.print_ascii_banner("Clock Stopped")


# Run main only when the file is executed directly rather than imported
if __name__ == "__main__":
    Main_Process.main()