########################################################################################
# Date: 2026-09-07
# Script Name: PasswordGen.py
# Author: omegazyph
# Updated: 2026-12-11
# Description:
#   A command-line password and secure hexadecimal token generator styled in the
#   omegazyph terminal suite aesthetic, using the cryptographically secure secrets
#   module instead of random with configurable length and character repetition.
########################################################################################

# Import standard library modules needed for screen clearing, secure randomness,
# character sets, standard output streaming, and typewriter timing delays.
import os
import secrets
import string
import sys
import time


class PasswordGeneratorCLI:
    """Command-line tool for generating cryptographically secure passwords and tokens."""

    def __init__(self) -> None:
        """Initialize ANSI colors, terminal width, character pool, and ASCII banner."""
        # Set a consistent terminal display width for banners, borders, and headers.
        self.terminal_width: int = 76

        # Combine uppercase letters, lowercase letters, digits, and punctuation symbols
        # into one character pool for cryptographic password selection.
        self.character_pool: str = (
            string.ascii_uppercase
            + string.ascii_lowercase
            + string.digits
            + string.punctuation
        )

        # Define ANSI 24-bit RGB color codes and text formatting sequences for the CLI.
        self.magenta: str = "\033[38;2;255;0;144m"
        self.cyan: str = "\033[38;2;0;255;255m"
        self.green: str = "\033[38;2;57;255;20m"
        self.yellow: str = "\033[38;2;255;215;0m"
        self.red: str = "\033[38;2;255;49;49m"
        self.white: str = "\033[38;2;240;240;240m"
        self.bold: str = "\033[1m"
        self.reset: str = "\033[0m"

        # Store each line of the custom ASCII art banner in order from top to bottom.
        self.ascii_banner: list[str] = [
            r"  ____  __  __ _____ ____    _     _________   ______  _   _ ",
            r" / __ \|  \/  | ____/ ___|  / \   |__  /\ \ / /  _ \| | | |",
            r"| |  | | |\/| |  _|| |  _  / _ \    / /  \ V /| |_) | |_| |",
            r"| |__| | |  | | |__| |_| |/ ___ \  / /_   | | |  __/|  _  |",
            r" \____/|_|  |_|_____\____/_/   \_\/____|  |_| |_|   |_| |_|",
        ]

    def clear_screen(self) -> None:
        """Clear the terminal screen across Linux and Windows environments."""
        # Use 'cls' on Windows ('nt') and 'clear' on POSIX systems such as Linux.
        clear_command: str = "cls" if os.name == "nt" else "clear"
        os.system(clear_command)

    def typewriter_print(self, message: str, color: str = "", delay: float = 0.015) -> None:
        """Print a message character-by-character with a terminal typewriter effect."""
        # Apply the requested ANSI color before writing characters to stdout.
        sys.stdout.write(color)

        # Write one character at a time and flush stdout so the delay is visible.
        for character in message:
            sys.stdout.write(character)
            sys.stdout.flush()
            time.sleep(delay)

        # Reset ANSI styling and end the line after all characters are printed.
        sys.stdout.write(f"{self.reset}\n")
        sys.stdout.flush()

    def print_centered_header(self, title: str, border_character: str = "=") -> None:
        """Print a centered section header framed by box-drawing borders."""
        # Build top and bottom border lines matching the configured terminal width.
        border_line: str = border_character * self.terminal_width

        # Pad and center the section title inside the terminal width.
        centered_title: str = f" {title} ".center(self.terminal_width, " ")

        # Print the top border, bold cyan title, and bottom border.
        print(f"{self.magenta}{border_line}{self.reset}")
        print(f"{self.bold}{self.cyan}{centered_title}{self.reset}")
        print(f"{self.magenta}{border_line}{self.reset}")

    def display_banner(self) -> None:
        """Render the full omegazyph ASCII art banner and suite subtitle."""
        # Start with a clean screen before drawing the banner frame.
        self.clear_screen()

        # Construct double-line box-drawing top and bottom borders.
        top_border: str = "╔" + ("═" * (self.terminal_width - 2)) + "╗"
        bottom_border: str = "╚" + ("═" * (self.terminal_width - 2)) + "╝"

        # Print top border and each centered ASCII art line inside side borders.
        print(f"{self.magenta}{top_border}{self.reset}")
        for line in self.ascii_banner:
            padded_line: str = line.center(self.terminal_width - 2)
            print(
                f"{self.magenta}║{self.cyan}{self.bold}{padded_line}"
                f"{self.reset}{self.magenta}║{self.reset}"
            )

        # Print the suite subtitle centered inside the frame, followed by the bottom border.
        subtitle: str = "[ OMEGAZYPH SECURITY SUITE :: CRYPTOGRAPHIC PASSWORD GENERATOR ]"
        padded_subtitle: str = subtitle.center(self.terminal_width - 2)
        print(
            f"{self.magenta}║{self.yellow}{padded_subtitle}"
            f"{self.reset}{self.magenta}║{self.reset}"
        )
        print(f"{self.magenta}{bottom_border}{self.reset}\n")

        # Show an initialization message explaining that 'secrets' is used for randomness.
        self.typewriter_print(
            "[*] Initializing entropy pool via Python 'secrets' module...",
            color=self.green,
            delay=0.012,
        )

    def prompt_password_length(self) -> int:
        """Prompt the user until a valid positive integer length is entered."""
        # Loop until the user provides a valid integer length of at least 1.
        while True:
            raw_length: str = input(
                f"\n{self.cyan}[?]{self.reset} Enter desired password length: "
            ).strip()

            # Convert the string input to an integer and catch non-numeric values.
            try:
                password_length: int = int(raw_length)
            except ValueError:
                self.typewriter_print(
                    "[!] Invalid input. Please enter a whole number.",
                    color=self.red,
                    delay=0.01,
                )
                continue

            # Reject zero or negative lengths so a valid password is always produced.
            if password_length < 1:
                self.typewriter_print(
                    "[!] Password length must be at least 1 character.",
                    color=self.red,
                    delay=0.01,
                )
                continue

            return password_length

    def prompt_repetition_choice(self, password_length: int) -> int:
        """Prompt for character repetition mode and validate unique-character capacity."""
        # Loop until a valid mode (1 or 2) that fits the requested length is chosen.
        while True:
            print(f"\n{self.magenta}--- Character Repetition Mode ---{self.reset}")
            print(f"  {self.cyan}[1]{self.reset} No repetition (every character is unique)")
            print(f"  {self.cyan}[2]{self.reset} Allow repetition (full cryptographic entropy)")
            raw_choice: str = input(
                f"{self.cyan}[?]{self.reset} Select option (1 or 2): "
            ).strip()

            # Parse the user's menu selection into an integer.
            try:
                repetition_choice: int = int(raw_choice)
            except ValueError:
                self.typewriter_print(
                    "[!] Invalid selection. Enter 1 or 2.",
                    color=self.red,
                    delay=0.01,
                )
                continue

            # Ensure the user selects either mode 1 or mode 2.
            if repetition_choice not in (1, 2):
                self.typewriter_print(
                    "[!] Choice must be 1 or 2.",
                    color=self.red,
                    delay=0.01,
                )
                continue

            # Prevent requesting more unique characters than exist in character_pool.
            if repetition_choice == 1 and password_length > len(self.character_pool):
                self.typewriter_print(
                    f"[!] Length ({password_length}) exceeds max unique character pool "
                    f"({len(self.character_pool)}).",
                    color=self.red,
                    delay=0.01,
                )
                continue

            return repetition_choice

    def generate_unique_password(self, password_length: int) -> str:
        """Generate a password with unique characters using secrets.choice."""
        # Copy the character pool into a mutable list so used characters can be removed.
        available_characters: list[str] = list(self.character_pool)
        selected_characters: list[str] = []

        # Pick a cryptographically secure character and remove it so it cannot repeat.
        for _ in range(password_length):
            chosen_character: str = secrets.choice(available_characters)
            selected_characters.append(chosen_character)
            available_characters.remove(chosen_character)

        return "".join(selected_characters)

    def generate_repeated_password(self, password_length: int) -> str:
        """Generate a password allowing repeated characters using secrets.choice."""
        selected_characters: list[str] = []

        # Draw each character independently from the full pool using secrets.choice.
        for _ in range(password_length):
            chosen_character: str = secrets.choice(self.character_pool)
            selected_characters.append(chosen_character)

        return "".join(selected_characters)

    def generate_hex_token(self, token_bytes: int = 16) -> str:
        """Generate a cryptographically secure hexadecimal token."""
        # Generate a hex token of token_bytes random bytes (16 bytes = 32 hex chars).
        return secrets.token_hex(token_bytes)

    def display_results(
        self,
        generated_password: str,
        generated_token: str,
        password_length: int,
        repetition_choice: int,
    ) -> None:
        """Render the generated credentials inside a styled box-drawing frame."""
        # Convert the numeric mode choice into a clear human-readable label.
        mode_description: str = (
            "Unique Characters Only" if repetition_choice == 1 else "Repetition Allowed"
        )

        # Print the summary block with metadata, password, and hexadecimal token.
        print()
        self.print_centered_header("GENERATED CREDENTIALS", border_character="═")
        print(
            f"{self.yellow}  Length        :{self.reset} "
            f"{self.white}{password_length} characters{self.reset}"
        )
        print(
            f"{self.yellow}  Entropy Mode  :{self.reset} "
            f"{self.white}{mode_description}{self.reset}"
        )
        print(f"{self.magenta}{'-' * self.terminal_width}{self.reset}")
        print(
            f"{self.green}{self.bold}  Password      :{self.reset} "
            f"{self.white}{generated_password}{self.reset}"
        )
        print(
            f"{self.cyan}{self.bold}  Hex Token     :{self.reset} "
            f"{self.white}{generated_token}{self.reset}"
        )
        print(f"{self.magenta}{'═' * self.terminal_width}{self.reset}\n")

    def prompt_run_again(self) -> bool:
        """Ask the user whether to generate another password and token."""
        # Loop until the user enters a recognized yes or no response.
        while True:
            answer: str = input(
                f"{self.cyan}[?]{self.reset} Generate another password? (y/n): "
            ).strip().lower()

            if answer in ("y", "yes"):
                return True
            if answer in ("n", "no"):
                return False

            self.typewriter_print(
                "[!] Please enter 'y' or 'n'.",
                color=self.red,
                delay=0.01,
            )

    def run(self) -> None:
        """Execute the main interactive command-line loop."""
        # Repeat generation cycles until the user chooses to exit.
        while True:
            self.display_banner()
            password_length: int = self.prompt_password_length()
            repetition_choice: int = self.prompt_repetition_choice(password_length)

            # Inform the user while the password and token are being generated.
            self.typewriter_print(
                "\n[*] Generating cryptographically secure credentials...",
                color=self.cyan,
                delay=0.012,
            )

            # Select the generation method based on the user's repetition choice.
            if repetition_choice == 1:
                generated_password: str = self.generate_unique_password(password_length)
            else:
                generated_password = self.generate_repeated_password(password_length)

            # Always generate a 16-byte hexadecimal token alongside the password.
            generated_token: str = self.generate_hex_token(16)

            # Display both outputs and ask whether to run another round.
            self.display_results(
                generated_password=generated_password,
                generated_token=generated_token,
                password_length=password_length,
                repetition_choice=repetition_choice,
            )

            if not self.prompt_run_again():
                self.typewriter_print(
                    "[*] Exiting PasswordGen. Stay secure.",
                    color=self.magenta,
                    delay=0.015,
                )
                break


def main() -> None:
    """Entry point for the omegazyph command-line password generator."""
    # Instantiate the CLI application and run it with graceful Ctrl+C handling.
    application = PasswordGeneratorCLI()
    try:
        application.run()
    except KeyboardInterrupt:
        print("\n\033[38;2;255;49;49m[!] Interrupted by user. Exiting cleanly.\033[0m")


if __name__ == "__main__":
    main()
