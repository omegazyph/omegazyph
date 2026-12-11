########################################################################################
# Date: 2019-03-12
# Script Name: Tic_Tac_Toe.py
# Author: omegazyph
# Updated: 2026-12-11
# Description:
#   A command-line two-player Tic Tac Toe game styled in the omegazyph terminal
#   suite aesthetic, supporting configurable board sizes, coordinate validation,
#   formatted grid rendering, win detection across rows, columns, and diagonals,
#   and full inline documentation.
########################################################################################

# Import standard library modules for screen clearing, cyclic turn rotation,
# standard output flushing, and typewriter animation delays.
import itertools
import os
import sys
import time


class TicTacToeGame:
    """Command-line two-player Tic Tac Toe game with custom board sizes and styling."""

    def __init__(self, board_size: int = 3) -> None:
        """Initialize board dimensions, player turn cycle, markers, and ANSI colors."""
        # Store the grid dimension (for example, 3 for a 3x3 board).
        self.board_size: int = board_size

        # Build a 2D list initialized with zeros to represent empty board cells.
        self.game_board: list[list[int]] = self.create_empty_board(board_size)

        # Create an infinite cycle alternating between Player 1 and Player 2.
        self.player_cycle: itertools.cycle[int] = itertools.cycle([1, 2])
        self.current_player: int = next(self.player_cycle)

        # Set a consistent terminal display width for banners, borders, and headers.
        self.terminal_width: int = 76

        # Define ANSI 24-bit RGB color codes and text formatting sequences for the CLI.
        self.magenta: str = "\033[38;2;255;0;144m"
        self.cyan: str = "\033[38;2;0;255;255m"
        self.green: str = "\033[38;2;57;255;20m"
        self.yellow: str = "\033[38;2;255;215;0m"
        self.red: str = "\033[38;2;255;49;49m"
        self.white: str = "\033[38;2;240;240;240m"
        self.dim: str = "\033[2m"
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

    def create_empty_board(self, board_size: int) -> list[list[int]]:
        """Construct a square two-dimensional grid filled with zeros."""
        # Build each row explicitly without shorthand nested list comprehensions.
        empty_board: list[list[int]] = []
        for _ in range(board_size):
            new_row: list[int] = []
            for _ in range(board_size):
                new_row.append(0)
            empty_board.append(new_row)
        return empty_board

    def clear_screen(self) -> None:
        """Clear the terminal screen across Linux and Windows environments."""
        # Use 'cls' on Windows ('nt') and 'clear' on POSIX systems such as Linux.
        clear_command: str = "cls" if os.name == "nt" else "clear"
        os.system(clear_command)

    def typewriter_print(self, message: str, color: str = "", delay: float = 0.012) -> None:
        """Print a message character-by-character with a terminal typewriter effect."""
        # Apply the requested ANSI color before writing characters to stdout.
        sys.stdout.write(color)

        # Write one character at a time and flush stdout so the delay is visible.
        for character in message:
            sys.stdout.write(character)
            sys.stdout.flush()
            time.sleep(delay)

        # Reset ANSI styling and finish with a newline.
        sys.stdout.write(f"{self.reset}\n")
        sys.stdout.flush()

    def print_centered_header(self, title: str, border_character: str = "=") -> None:
        """Print a centered section header framed by box-drawing borders."""
        # Build top and bottom border lines matching the configured terminal width.
        border_line: str = border_character * self.terminal_width

        # Center the title text inside the terminal width.
        centered_title: str = f" {title} ".center(self.terminal_width, " ")

        # Render the header frame in magenta and bold cyan.
        print(f"{self.magenta}{border_line}{self.reset}")
        print(f"{self.bold}{self.cyan}{centered_title}{self.reset}")
        print(f"{self.magenta}{border_line}{self.reset}")

    def display_banner(self) -> None:
        """Render the full omegazyph ASCII art banner and game subtitle."""
        # Clear the screen so the board and header stay cleanly positioned.
        self.clear_screen()

        # Construct double-line box-drawing top and bottom borders.
        top_border: str = "╔" + ("═" * (self.terminal_width - 2)) + "╗"
        bottom_border: str = "╚" + ("═" * (self.terminal_width - 2)) + "╝"

        # Print the top border and each centered line of the ASCII logo.
        print(f"{self.magenta}{top_border}{self.reset}")
        for line in self.ascii_banner:
            padded_line: str = line.center(self.terminal_width - 2)
            print(
                f"{self.magenta}║{self.cyan}{self.bold}{padded_line}"
                f"{self.reset}{self.magenta}║{self.reset}"
            )

        # Print the game subtitle centered inside the frame, followed by the bottom border.
        subtitle: str = (
            f"[ OMEGAZYPH ARCADE SUITE :: TIC TAC TOE ({self.board_size}x{self.board_size}) ]"
        )
        padded_subtitle: str = subtitle.center(self.terminal_width - 2)
        print(
            f"{self.magenta}║{self.yellow}{padded_subtitle}"
            f"{self.reset}{self.magenta}║{self.reset}"
        )
        print(f"{self.magenta}{bottom_border}{self.reset}\n")

    def format_cell_token(self, cell_value: int) -> str:
        """Convert a numeric board cell value into a colored X, O, or empty dot."""
        # Player 1 uses cyan 'X', Player 2 uses magenta 'O', and empty cells show '.'.
        if cell_value == 1:
            return f"{self.cyan}{self.bold}X{self.reset}"
        if cell_value == 2:
            return f"{self.magenta}{self.bold}O{self.reset}"
        return f"{self.dim}.{self.reset}"

    def display_board(self) -> None:
        """Render the current game board with column/row coordinates and grid lines."""
        # Build the column index header row across the top of the grid.
        column_labels: list[str] = []
        for column_index in range(self.board_size):
            column_labels.append(f"{self.yellow}{column_index:^3}{self.reset}")

        print("      " + " ".join(column_labels))

        # Build a horizontal separator matching the board width.
        horizontal_rule: str = "    +" + ("---+" * self.board_size)
        print(f"{self.magenta}{horizontal_rule}{self.reset}")

        # Print each row labeled with its row index and formatted cell tokens.
        for row_index in range(self.board_size):
            formatted_cells: list[str] = []
            for column_index in range(self.board_size):
                cell_value: int = self.game_board[row_index][column_index]
                formatted_cells.append(f" {self.format_cell_token(cell_value)} ")

            row_content: str = f"{self.magenta}|{self.reset}".join(formatted_cells)
            print(
                f" {self.yellow}{row_index:>2}{self.reset} "
                f"{self.magenta}|{self.reset}{row_content}{self.magenta}|{self.reset}"
            )
            print(f"{self.magenta}{horizontal_rule}{self.reset}")
        print()

    def make_move(self, row_index: int, column_index: int) -> bool:
        """Place the current player's marker if the target cell is empty."""
        # Check whether the chosen cell is currently unoccupied (0).
        if self.game_board[row_index][column_index] == 0:
            self.game_board[row_index][column_index] = self.current_player
            return True

        # Notify the player if another mark is already in that position.
        self.typewriter_print(
            "[!] This position is already occupied. Choose another cell.",
            color=self.red,
            delay=0.01,
        )
        return False

    def is_winning_line(self, line_cells: list[int]) -> bool:
        """Return True when all cells in a line belong to the same active player."""
        # Empty lines or lines starting with an empty cell (0) cannot be winning lines.
        first_cell: int = line_cells[0]
        if first_cell == 0:
            return False

        # Verify every cell in the line matches the first cell.
        for cell_value in line_cells:
            if cell_value != first_cell:
                return False

        return True

    def check_win(self) -> bool:
        """Check all rows, columns, and both diagonals for a winning sequence."""
        # Check every horizontal row for a complete match.
        for row_index in range(self.board_size):
            if self.is_winning_line(self.game_board[row_index]):
                return True

        # Check every vertical column for a complete match.
        for column_index in range(self.board_size):
            column_cells: list[int] = []
            for row_index in range(self.board_size):
                column_cells.append(self.game_board[row_index][column_index])
            if self.is_winning_line(column_cells):
                return True

        # Check the top-left to bottom-right main diagonal.
        main_diagonal_cells: list[int] = []
        for index in range(self.board_size):
            main_diagonal_cells.append(self.game_board[index][index])
        if self.is_winning_line(main_diagonal_cells):
            return True

        # Check the top-right to bottom-left anti-diagonal and return its boolean result.
        anti_diagonal_cells: list[int] = []
        for index in range(self.board_size):
            anti_diagonal_cells.append(self.game_board[index][self.board_size - 1 - index])
        return bool(self.is_winning_line(anti_diagonal_cells))

    def is_board_full(self) -> bool:
        """Return True if no empty (0) cells remain anywhere on the board."""
        # Scan every cell in every row; return False as soon as an empty cell is found.
        for row_cells in self.game_board:
            for cell_value in row_cells:
                if cell_value == 0:
                    return False
        return True

    def prompt_coordinate(self, axis_name: str) -> int:
        """Prompt the current player for a valid row or column coordinate."""
        max_index: int = self.board_size - 1
        while True:
            raw_value: str = input(
                f"{self.cyan}[?]{self.reset} Enter {axis_name} (0 to {max_index}): "
            ).strip()

            # Parse the text input into an integer and reject non-numeric strings.
            try:
                coordinate: int = int(raw_value)
            except ValueError:
                self.typewriter_print(
                    f"[!] Invalid {axis_name}. Please enter a whole number.",
                    color=self.red,
                    delay=0.01,
                )
                continue

            # Ensure the coordinate falls inside the valid board boundaries.
            if 0 <= coordinate <= max_index:
                return coordinate

            self.typewriter_print(
                f"[!] Out of bounds. Choose a {axis_name} between 0 and {max_index}.",
                color=self.red,
                delay=0.01,
            )

    def play_game(self) -> None:
        """Run the main turn-by-turn match loop until a win or tie occurs."""
        game_over: bool = False

        # Continue alternating turns until a player wins or the board fills up.
        while not game_over:
            self.display_banner()

            # Show whose turn it is along with their assigned symbol (X or O).
            player_symbol: str = "X" if self.current_player == 1 else "O"
            player_color: str = self.cyan if self.current_player == 1 else self.magenta
            print(
                f"{self.yellow}[*] Active Turn :{self.reset} "
                f"{player_color}{self.bold}Player {self.current_player} ({player_symbol}){self.reset}\n"
            )

            self.display_board()

            # Keep prompting the current player until they pick an unoccupied cell.
            move_accepted: bool = False
            while not move_accepted:
                column_choice: int = self.prompt_coordinate("column")
                row_choice: int = self.prompt_coordinate("row")
                move_accepted = self.make_move(row_choice, column_choice)

            # Check whether the move just placed completed a winning line.
            if self.check_win():
                self.display_banner()
                self.display_board()
                self.print_centered_header("MATCH COMPLETE", border_character="═")
                self.typewriter_print(
                    f"[+] Victory! Player {self.current_player} ({player_symbol}) wins the match!",
                    color=self.green,
                    delay=0.015,
                )
                game_over = True
                break

            # Check whether all cells are filled without a winner (tie game).
            if self.is_board_full():
                self.display_banner()
                self.display_board()
                self.print_centered_header("MATCH COMPLETE", border_character="═")
                self.typewriter_print(
                    "[*] Board full! The match ends in a tie.",
                    color=self.yellow,
                    delay=0.015,
                )
                game_over = True
                break

            # Advance to the next player's turn.
            self.current_player = next(self.player_cycle)


def display_startup_screen() -> None:
    """Render the opening banner and match setup briefing before board selection."""
    # Clear the screen and draw the startup frame using the same omegazyph palette.
    clear_command: str = "cls" if os.name == "nt" else "clear"
    os.system(clear_command)

    terminal_width: int = 76
    magenta: str = "\033[38;2;255;0;144m"
    cyan: str = "\033[38;2;0;255;255m"
    green: str = "\033[38;2;57;255;20m"
    yellow: str = "\033[38;2;255;215;0m"
    white: str = "\033[38;2;240;240;240m"
    bold: str = "\033[1m"
    reset: str = "\033[0m"

    ascii_banner: list[str] = [
        r"  ____  __  __ _____ ____    _     _________   ______  _   _ ",
        r" / __ \|  \/  | ____/ ___|  / \   |__  /\ \ / /  _ \| | | |",
        r"| |  | | |\/| |  _|| |  _  / _ \    / /  \ V /| |_) | |_| |",
        r"| |__| | |  | | |__| |_| |/ ___ \  / /_   | | |  __/|  _  |",
        r" \____/|_|  |_|_____\____/_/   \_\/____|  |_| |_|   |_| |_|",
    ]

    top_border: str = "╔" + ("═" * (terminal_width - 2)) + "╗"
    bottom_border: str = "╚" + ("═" * (terminal_width - 2)) + "╝"

    print(f"{magenta}{top_border}{reset}")
    for line in ascii_banner:
        padded_line: str = line.center(terminal_width - 2)
        print(f"{magenta}║{cyan}{bold}{padded_line}{reset}{magenta}║{reset}")

    subtitle: str = "[ OMEGAZYPH ARCADE SUITE :: TIC TAC TOE GRID ARENA ]"
    padded_subtitle: str = subtitle.center(terminal_width - 2)
    print(f"{magenta}║{yellow}{padded_subtitle}{reset}{magenta}║{reset}")
    print(f"{magenta}{bottom_border}{reset}\n")

    # Print a concise briefing showing player assignments and grid rules.
    sys.stdout.write(green)
    intro_line: str = "[*] Two-player arena initialized. Choose any square grid size (3x3 or larger)."
    for character in intro_line:
        sys.stdout.write(character)
        sys.stdout.flush()
        time.sleep(0.012)
    sys.stdout.write(f"{reset}\n\n")
    sys.stdout.flush()

    print(f"{cyan}{bold}  Player 1 : X{reset} {white}(Cyan){reset}")
    print(f"{magenta}{bold}  Player 2 : O{reset} {white}(Magenta){reset}")
    print(f"{yellow}  Win Rule : Complete a full row, column, or main/anti diagonal{reset}")


def prompt_board_size() -> int:
    """Prompt the user for a valid board dimension (minimum 3x3)."""
    cyan: str = "\033[38;2;0;255;255m"
    red: str = "\033[38;2;255;49;49m"
    reset: str = "\033[0m"

    while True:
        raw_size: str = input(
            f"\n{cyan}[?]{reset} Enter the size of the Tic Tac Toe board (minimum 3, e.g., 3): "
        ).strip()

        # Safely parse the board size input instead of crashing on bad text.
        try:
            board_size: int = int(raw_size)
        except ValueError:
            print(f"{red}[!] Invalid input. Please enter a whole number.{reset}")
            continue

        if board_size < 3:
            print(f"{red}[!] The board size must be at least 3.{reset}")
            continue

        return board_size


def prompt_play_again() -> bool:
    """Ask the user if they want to start another Tic Tac Toe match."""
    cyan: str = "\033[38;2;0;255;255m"
    red: str = "\033[38;2;255;49;49m"
    reset: str = "\033[0m"

    while True:
        answer: str = input(f"\n{cyan}[?]{reset} Play again? (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print(f"{red}[!] Please enter 'y' or 'n'.{reset}")


def main() -> None:
    """Entry point for running one or more Tic Tac Toe sessions."""
    magenta: str = "\033[38;2;255;0;144m"
    reset: str = "\033[0m"

    while True:
        display_startup_screen()
        selected_board_size: int = prompt_board_size()
        game_session = TicTacToeGame(board_size=selected_board_size)
        game_session.play_game()

        if not prompt_play_again():
            print(f"\n{magenta}[*] Exiting Tic Tac Toe. Thanks for playing!{reset}")
            break


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\033[38;2;255;49;49m[!] Interrupted by user. Exiting cleanly.\033[0m")
