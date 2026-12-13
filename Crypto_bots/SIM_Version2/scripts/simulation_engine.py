# ==============================================================================
# Date: 2026-12-12
# Script Name: simulation_engine.py
# Author: omegazyph
# Date Updated: 2026-12-13
# Description: Runs the simulated drop re-buy and profit target trading loop
#              against exchange ticker data, persists simulated trades to CSV,
#              and writes a current status snapshot for the Flask dashboard.
# Project Structure:
#     Simulation_Trading_Bot/
#     ├── configuration/
#     │   └── configuration.json
#     ├── data/
#     │   ├── simulation_status.json
#     │   └── trading_log.csv
#     ├── dashboard/
#     │   └── app.py
#     └── scripts/
#         └── simulation_engine.py
# ==============================================================================


class Imports:
    """Holds imported standard and third-party modules for the simulation engine."""

    # Import csv module for reading and writing trade log files
    import csv

    # Import json module for loading configuration and writing status snapshots
    import json

    # Import os module for environment variables and operating system detection
    import os

    # Import sys module for checking whether standard output is a terminal (isatty)
    import sys

    # Import time module for timestamps and sleep intervals
    import time

    # Import Path for cross-platform filesystem path handling
    from pathlib import Path

    # Import Any for flexible type annotations
    from typing import Any

    # Import ccxt for fetching live exchange ticker data
    import ccxt

    # Import colorama components for colored terminal output
    from colorama import Fore, Style, init

    # Import load_dotenv for loading environment variables from a .env file
    from dotenv import load_dotenv


# Initialize colorama with automatic color reset and ANSI escape sequences preserved
Imports.init(autoreset=True, strip=False)
# Load any environment variables defined in a .env file
Imports.load_dotenv()

# Starting simulated wallet cash balance in base currency
STARTING_WALLET_BALANCE = 20.00
# Default percentage drop from the last buy price needed for a simulated re-buy
DEFAULT_REBUY_DROP_PERCENT = 15.0
# Default percentage profit gain above average cost needed for a simulated sell
DEFAULT_PROFIT_TARGET_PERCENT = 15.0
# Default simulated dollar order size per initial buy or re-buy
DEFAULT_ORDER_AMOUNT_USD = 2.00
# Maximum number of recent trade lines shown in terminal activity output
MAXIMUM_ACTIVITY_ENTRIES = 5
# Maximum number of recent trade rows exported to the JSON dashboard snapshot
MAXIMUM_RECENT_TRADES = 25

# Custom 24-bit ANSI RGB magenta color escape sequence for headers
MAGENTA = "\033[38;2;255;0;144m"


class TerminalColors:
    """Provides consistent terminal color constants for simulation output."""

    # Bright magenta for headers and banner borders
    HEADER = MAGENTA + Imports.Style.BRIGHT
    # Bright green for cash, profits, and buy indicators
    MONEY = Imports.Fore.GREEN + Imports.Style.BRIGHT
    # Bright yellow for price highlights
    PRICE = Imports.Fore.YELLOW + Imports.Style.BRIGHT
    # Bright cyan for strategy signal indicators
    SIGNAL = Imports.Fore.CYAN + Imports.Style.BRIGHT
    # Bright red for sell indicators and negative profit/loss
    SELL = Imports.Fore.RED + Imports.Style.BRIGHT
    # Bright blue for status and loop refresh messages
    SYSTEM = Imports.Fore.BLUE + Imports.Style.BRIGHT
    # Bright red for error and warning messages
    ERROR = Imports.Fore.RED + Imports.Style.BRIGHT
    # Reset color formatting back to terminal default
    RESET = Imports.Style.RESET_ALL


class ProjectWorkspace:
    """Resolves project folder paths and loads simulation configuration."""

    def __init__(self) -> None:
        """Initialize directory and file paths relative to this script."""
        # Resolve the absolute path of this script file
        script_file_path = Imports.Path(__file__).resolve()
        # Resolve the project root folder two levels up from scripts/simulation_engine.py
        self.project_folder: Imports.Path = script_file_path.parent.parent
        # Set path to configuration/configuration.json
        self.configuration_file: Imports.Path = (
            self.project_folder / "configuration" / "configuration.json"
        )
        # Set path to data/trading_log.csv
        self.trading_log_file: Imports.Path = self.project_folder / "data" / "trading_log.csv"
        # Set path to data/simulation_status.json
        self.status_snapshot_file: Imports.Path = (
            self.project_folder / "data" / "simulation_status.json"
        )

    def load_configuration(self) -> dict[str, Imports.Any]:
        """Load simulation configuration from JSON with safe fallback values."""
        # Build default fallback dictionary for global settings and trading pairs
        fallback_configuration: dict[str, Imports.Any] = {
            "global_settings": {
                "check_interval_seconds": 30,
                "max_buy_attempts": 3,
                "base_currency": "USDT",
                "order_amount_usd": DEFAULT_ORDER_AMOUNT_USD,
                "rebuy_drop_percent": DEFAULT_REBUY_DROP_PERCENT,
                "profit_target_percent": DEFAULT_PROFIT_TARGET_PERCENT,
            },
            "trading_pairs": [],
        }

        # Return fallback configuration if configuration.json does not exist
        if not self.configuration_file.exists():
            return fallback_configuration

        # Open and parse configuration.json as UTF-8 JSON
        try:
            with self.configuration_file.open(mode="r", encoding="utf-8") as configuration_file:
                loaded_data = Imports.json.load(configuration_file)
        # Handle file access errors or invalid JSON syntax without crashing
        except (OSError, Imports.json.JSONDecodeError) as read_error:
            print(
                f"{TerminalColors.ERROR}Configuration read warning: "
                f"{read_error}{TerminalColors.RESET}"
            )
            return fallback_configuration

        # Return fallback configuration if top-level JSON is not a dictionary
        if not isinstance(loaded_data, dict):
            return fallback_configuration

        # Copy fallback global settings so missing keys retain safe defaults
        merged_globals = dict(fallback_configuration["global_settings"])
        # Retrieve global_settings section from loaded JSON data
        loaded_globals = loaded_data.get("global_settings")
        # Merge each configured global setting key into merged_globals
        if isinstance(loaded_globals, dict):
            for setting_key, setting_value in loaded_globals.items():
                merged_globals[setting_key] = setting_value

        # Retrieve trading_pairs list from loaded JSON data
        loaded_pairs = loaded_data.get("trading_pairs")
        # Default to an empty list if trading_pairs is missing or not a list
        if not isinstance(loaded_pairs, list):
            loaded_pairs = []

        # Return merged global settings and validated trading pairs list
        return {
            "global_settings": merged_globals,
            "trading_pairs": loaded_pairs,
        }


class SimulationStorage:
    """Handles CSV trade logging, state restoration, and dashboard snapshots."""

    def __init__(self, workspace: ProjectWorkspace) -> None:
        """Store references to project configuration and data paths."""
        # Store workspace instance reference
        self.workspace: ProjectWorkspace = workspace
        # Store direct path to the CSV trade log file
        self.trading_log_file: Imports.Path = workspace.trading_log_file
        # Store direct path to the JSON status snapshot file
        self.status_snapshot_file: Imports.Path = workspace.status_snapshot_file

    def append_trade_record(
        self,
        symbol: str,
        side: str,
        coin_amount: float,
        execution_price: float,
        wallet_after: float,
        note_text: str,
    ) -> None:
        """Append a single simulated trade row to the CSV log file."""
        # Ensure parent directory for the CSV log file exists
        self.trading_log_file.parent.mkdir(parents=True, exist_ok=True)
        # Capture full timestamp for the CSV record
        full_timestamp = Imports.time.strftime("%Y-%m-%d %H:%M:%S")
        # Check if CSV log file already exists before appending
        file_already_exists = self.trading_log_file.exists()

        # Open CSV log file in append mode and write header if needed plus the trade row
        try:
            with self.trading_log_file.open(mode="a", newline="", encoding="utf-8") as log_file:
                csv_writer = Imports.csv.writer(log_file)
                # Write column headers only when creating a new CSV file
                if not file_already_exists:
                    csv_writer.writerow(
                        ["Timestamp", "Symbol", "Side", "Amount", "Price", "Wallet", "Note"]
                    )
                # Write formatted trade values to the CSV file
                csv_writer.writerow(
                    [
                        full_timestamp,
                        symbol,
                        side,
                        f"{coin_amount:.8f}",
                        f"{execution_price:.8f}",
                        f"{wallet_after:.2f}",
                        note_text,
                    ]
                )
        # Report file or CSV write errors without stopping the simulation loop
        except (OSError, Imports.csv.Error) as write_error:
            print(
                f"{TerminalColors.ERROR}Trade log write error: "
                f"{write_error}{TerminalColors.RESET}"
            )

    def read_log_rows(self) -> list[dict[str, str]]:
        """Read all rows from the simulation CSV log safely."""
        # Return empty list if the CSV log file does not exist yet
        if not self.trading_log_file.exists():
            return []

        # Read all CSV rows into a list of dictionaries using column headers as keys
        try:
            with self.trading_log_file.open(mode="r", encoding="utf-8", newline="") as log_file:
                return list(Imports.csv.DictReader(log_file))
        # Report read errors and return an empty list safely
        except (OSError, Imports.csv.Error) as read_error:
            print(
                f"{TerminalColors.ERROR}Trade log read error: "
                f"{read_error}{TerminalColors.RESET}"
            )
            return []

    def load_recent_trades(self) -> list[dict[str, str]]:
        """Return the most recent trade rows formatted for the dashboard."""
        # Read all existing rows from the CSV log
        all_rows = self.read_log_rows()
        # Return empty list if there are no recorded trades
        if not all_rows:
            return []

        # Collect the newest MAXIMUM_RECENT_TRADES rows in reverse order (newest first)
        cleaned_trades: list[dict[str, str]] = []
        for row in reversed(all_rows[-MAXIMUM_RECENT_TRADES:]):
            cleaned_trades.append(
                {
                    "timestamp": str(row.get("Timestamp", "")),
                    "symbol": str(row.get("Symbol", "")),
                    "side": str(row.get("Side", "")),
                    "amount": str(row.get("Amount", "")),
                    "price": str(row.get("Price", "")),
                    "wallet": str(row.get("Wallet", "")),
                    "note": str(row.get("Note", "")),
                }
            )
        # Return formatted recent trade list
        return cleaned_trades

    def write_status_snapshot(
        self,
        wallet_cash: float,
        realized_profit_loss: float,
        unrealized_profit_loss: float,
        base_currency: str,
        check_interval_seconds: int,
        position_rows: list[dict[str, Imports.Any]],
        recent_trades: list[dict[str, str]],
    ) -> None:
        """Write a JSON snapshot for the Flask web dashboard to read."""
        # Ensure parent directory for the JSON snapshot exists
        self.status_snapshot_file.parent.mkdir(parents=True, exist_ok=True)
        # Build JSON payload containing current balances, P/L, positions, and recent trades
        snapshot_payload: dict[str, Imports.Any] = {
            "updated_at": Imports.time.strftime("%Y-%m-%d %H:%M:%S"),
            "wallet_cash": round(wallet_cash, 2),
            "realized_profit_loss": round(realized_profit_loss, 2),
            "unrealized_profit_loss": round(unrealized_profit_loss, 2),
            "base_currency": base_currency,
            "check_interval_seconds": check_interval_seconds,
            "positions": position_rows,
            "recent_trades": recent_trades,
        }

        # Write JSON snapshot to disk with readable indentation
        try:
            with self.status_snapshot_file.open(mode="w", encoding="utf-8") as snapshot_file:
                Imports.json.dump(snapshot_payload, snapshot_file, indent=4)
        # Report snapshot write errors without halting the engine
        except OSError as snapshot_error:
            print(
                f"{TerminalColors.ERROR}Snapshot write warning: "
                f"{snapshot_error}{TerminalColors.RESET}"
            )


class PortfolioTracker:
    """Tracks simulated cash, open positions, and recent terminal activity."""

    def __init__(self, starting_balance: float = STARTING_WALLET_BALANCE) -> None:
        """Initialize portfolio balances, positions, and recent activity feed."""
        # Store initial starting wallet balance
        self.starting_balance: float = starting_balance
        # Initialize current available wallet balance to starting balance
        self.wallet_balance: float = starting_balance
        # Initialize dictionary mapping trading symbols to open/waiting position state
        self.positions_state: dict[str, dict[str, Imports.Any]] = {}
        # Initialize list holding recent terminal activity strings
        self.recent_activity_messages: list[str] = []

    @staticmethod
    def _empty_position() -> dict[str, Imports.Any]:
        """Return a reset position dictionary for a symbol."""
        # Return default WAITING position dictionary with zeroed quantities and cost
        return {
            "status": "WAITING",
            "coins": 0.0,
            "total_cost": 0.0,
            "last_price": 0.0,
            "count": 0,
        }

    def ensure_position(self, symbol: str) -> dict[str, Imports.Any]:
        """Return an existing position entry or create a waiting entry."""
        # Create a new WAITING position dictionary if symbol is not yet tracked
        if symbol not in self.positions_state:
            self.positions_state[symbol] = self._empty_position()
        # Return the tracked position dictionary for this symbol
        return self.positions_state[symbol]

    def record_activity(
        self,
        side: str,
        symbol: str,
        execution_price: float,
        note_text: str = "",
        timestamp_text: str | None = None,
    ) -> None:
        """Prepend a formatted activity entry to the recent RAM activity list."""
        # Use provided timestamp_text or current HH:MM:SS time
        short_timestamp = timestamp_text or Imports.time.strftime("%H:%M:%S")
        # Select green color for BUY sides and red color for SELL sides
        if "BUY" in side:
            side_color = TerminalColors.MONEY
        else:
            side_color = TerminalColors.SELL

        # Append note text suffix if a note is provided
        note_suffix = f" - {note_text}" if note_text else ""
        # Format activity line with timestamp, colored side, symbol, price, and optional note
        activity_entry = (
            f"[{short_timestamp}] {side_color}{side:<10}{TerminalColors.RESET} "
            f"{symbol} at ${execution_price:,.4f}{note_suffix}"
        )
        # Insert newest activity line at the front of the list
        self.recent_activity_messages.insert(0, activity_entry)
        # Drop oldest activity entry if list exceeds MAXIMUM_ACTIVITY_ENTRIES
        if len(self.recent_activity_messages) > MAXIMUM_ACTIVITY_ENTRIES:
            self.recent_activity_messages.pop()

    def restore_from_rows(self, log_rows: list[dict[str, str]]) -> None:
        """Rebuild open trade positions, wallet balance, and recent activity."""
        # Reset positions, wallet balance, and activity list before replaying CSV rows
        self.positions_state = {}
        self.wallet_balance = self.starting_balance
        self.recent_activity_messages = []

        # Return immediately if there are no log rows to replay
        if not log_rows:
            return

        # Replay every historical trade row to rebuild open holdings and wallet balance
        for row in log_rows:
            try:
                symbol = str(row["Symbol"]).strip()
                side = str(row["Side"]).strip()
                trade_price = float(row["Price"])
                trade_amount = float(row["Amount"])
                self.wallet_balance = float(row["Wallet"])
            # Skip malformed rows with missing keys or invalid number conversions
            except (KeyError, TypeError, ValueError) as parse_error:
                print(
                    f"{TerminalColors.ERROR}Skipping malformed log row: "
                    f"{parse_error}{TerminalColors.RESET}"
                )
                continue

            # Update open position state on a simulated buy
            if side == "SIM_BUY":
                position = self.ensure_position(symbol)
                position["status"] = "HOLDING"
                position["coins"] = float(position["coins"]) + trade_amount
                position["total_cost"] = float(position["total_cost"]) + (
                    trade_amount * trade_price
                )
                position["last_price"] = trade_price
                position["count"] = int(position["count"]) + 1
            # Reset position state to empty WAITING state on a simulated sell
            elif side == "SIM_SELL":
                self.positions_state[symbol] = self._empty_position()

        # Populate recent activity lines from the last MAXIMUM_ACTIVITY_ENTRIES log rows
        for row in log_rows[-MAXIMUM_ACTIVITY_ENTRIES:]:
            try:
                side_text = str(row["Side"]).strip()
                symbol_text = str(row["Symbol"]).strip()
                price_value = float(row["Price"])
                note_value = str(row.get("Note", "")).strip()
                timestamp_parts = str(row["Timestamp"]).split(" ")
                # Extract HH:MM:SS portion if date and time are separated by a space
                time_only = (
                    timestamp_parts[1] if len(timestamp_parts) > 1 else str(row["Timestamp"])
                )
            # Skip malformed rows when rebuilding recent activity entries
            except (KeyError, TypeError, ValueError):
                continue

            # Record restored activity line
            self.record_activity(
                side=side_text,
                symbol=symbol_text,
                execution_price=price_value,
                note_text=note_value,
                timestamp_text=time_only,
            )


class SimulationEngine:
    """Coordinates market data polling, strategy decisions, and terminal output."""

    def __init__(self) -> None:
        """Set up workspace paths, storage, portfolio state, and exchange client."""
        # Create ProjectWorkspace instance
        self.workspace: ProjectWorkspace = ProjectWorkspace()
        # Create SimulationStorage instance bound to workspace
        self.storage: SimulationStorage = SimulationStorage(self.workspace)
        # Create PortfolioTracker instance initialized with starting wallet balance
        self.portfolio: PortfolioTracker = PortfolioTracker(STARTING_WALLET_BALANCE)
        # Initialize ccxt Crypto.com client with rate limiting enabled
        self.exchange: Imports.Any = Imports.ccxt.cryptocom({"enableRateLimit": True})

    @staticmethod
    def clear_terminal_screen() -> None:
        """Clear the terminal screen only when attached to an interactive terminal."""
        # Skip clearing when output is not attached to a live terminal (such as log redirects)
        if not Imports.sys.stdout.isatty():
            return

        # Use cls on Windows (nt) or clear on non-Windows when TERM is set
        if Imports.os.name == "nt":
            Imports.os.system("cls")
        elif Imports.os.environ.get("TERM"):
            Imports.os.system("clear")

    @staticmethod
    def print_banner() -> None:
        """Display the program header banner."""
        # Print top border of the banner
        print(
            f"{TerminalColors.HEADER}+------------------------------------------------------------------+"
        )
        # Print title line of the banner
        print(
            f"{TerminalColors.HEADER}|        WAYNE CRYPTO AUTOMATOR - SIMULATION VERSION 2           |"
        )
        # Print bottom border of the banner and reset terminal color
        print(
            f"{TerminalColors.HEADER}+------------------------------------------------------------------+{TerminalColors.RESET}"
        )

    def _sleep_until_next_cycle(self, check_interval_seconds: int) -> None:
        """Sleep in short intervals so keyboard interrupts exit immediately."""
        # Clamp negative intervals to zero seconds
        remaining_seconds = max(0, check_interval_seconds)
        # Sleep in up-to-1-second steps so Ctrl+C is caught promptly
        while remaining_seconds > 0:
            step_seconds = min(1.0, float(remaining_seconds))
            Imports.time.sleep(step_seconds)
            remaining_seconds -= step_seconds

    def execute_loop(self) -> None:
        """Run the main continuous simulation loop and exit cleanly on Ctrl+C."""
        # Clear terminal screen on startup
        self.clear_terminal_screen()
        # Restore wallet balance, positions, and recent activity from existing CSV log
        self.portfolio.restore_from_rows(self.storage.read_log_rows())

        # Run continuous simulation loop until interrupted with Ctrl+C
        try:
            while True:
                # Reload configuration settings and trading pairs on each cycle
                configuration_data = self.workspace.load_configuration()
                global_settings = configuration_data["global_settings"]
                trading_pairs = configuration_data["trading_pairs"]

                # Extract loop timing, buy limits, currency, order size, and percentages
                check_interval_seconds = int(global_settings.get("check_interval_seconds", 30))
                maximum_buy_attempts = int(global_settings.get("max_buy_attempts", 3))
                base_currency = str(global_settings.get("base_currency", "USDT"))
                order_amount_usd = float(
                    global_settings.get("order_amount_usd", DEFAULT_ORDER_AMOUNT_USD)
                )
                rebuy_drop_percent = float(
                    global_settings.get("rebuy_drop_percent", DEFAULT_REBUY_DROP_PERCENT)
                )
                profit_target_percent = float(
                    global_settings.get("profit_target_percent", DEFAULT_PROFIT_TARGET_PERCENT)
                )

                # Clear screen and redraw banner for the current cycle
                self.clear_terminal_screen()
                self.print_banner()

                # Calculate realized profit or loss against starting balance
                realized_profit_loss = (
                    self.portfolio.wallet_balance - self.portfolio.starting_balance
                )
                # Choose green for non-negative realized P/L or red for negative realized P/L
                if realized_profit_loss >= 0:
                    profit_color = TerminalColors.MONEY
                else:
                    profit_color = TerminalColors.SELL

                # Format current cycle timestamp
                current_timestamp = Imports.time.strftime("%Y-%m-%d %H:%M:%S")
                # Print timestamp header line
                print(
                    f"{TerminalColors.HEADER}Timestamp: {current_timestamp}"
                    f"{TerminalColors.RESET}"
                )
                # Print wallet balance and realized P/L summary line
                print(
                    f"{TerminalColors.HEADER}Wallet Cash: "
                    f"{TerminalColors.MONEY}${self.portfolio.wallet_balance:.2f} {base_currency}"
                    f"{TerminalColors.RESET} | "
                    f"{TerminalColors.HEADER}Realized P/L: "
                    f"{profit_color}${realized_profit_loss:+.2f}{TerminalColors.RESET}"
                )
                # Print table divider and column headers
                print("-" * 80)
                print(
                    f"{'SYMBOL':<11} {'STATUS':<12} {'PRICE':<13} "
                    f"{'TARGET/AVG':<13} {'P/L %':<10} {'BUYS':<8}"
                )
                print("-" * 80)

                # Initialize list of position rows for JSON snapshot and unrealized P/L total
                dashboard_positions: list[dict[str, Imports.Any]] = []
                total_unrealized_usd = 0.0

                # Evaluate each configured trading pair
                for pair_entry in trading_pairs:
                    # Skip entries that are not dictionaries
                    if not isinstance(pair_entry, dict):
                        continue
                    # Skip pairs explicitly marked disabled
                    if not pair_entry.get("enabled", True):
                        continue

                    # Extract and normalize symbol and initial buy threshold
                    symbol = str(pair_entry.get("symbol", "")).strip()
                    buy_threshold = float(pair_entry.get("buy_threshold", 0.0))
                    # Skip entries with an empty symbol
                    if not symbol:
                        continue

                    # Retrieve or initialize position state for this symbol
                    position = self.portfolio.ensure_position(symbol)

                    # Fetch latest ticker data and extract last trade price
                    try:
                        ticker_data = self.exchange.fetch_ticker(symbol)
                        current_price = float(ticker_data["last"])
                    # Handle network, exchange, key, type, or value errors for this ticker
                    except (
                        Imports.ccxt.NetworkError,
                        Imports.ccxt.ExchangeError,
                        KeyError,
                        TypeError,
                        ValueError,
                    ) as ticker_error:
                        print(
                            f"{TerminalColors.ERROR}Ticker error for {symbol}: "
                            f"{ticker_error}{TerminalColors.RESET}"
                        )
                        continue

                    # Format current price string for table and dashboard output
                    formatted_price = f"${current_price:,.4f}"

                    # Handle symbol when currently in WAITING (not holding) state
                    if position["status"] == "WAITING":
                        # Format target buy threshold price
                        formatted_target = f"${buy_threshold:,.4f}"
                        # Format colored SEARCHING status label
                        status_text = (
                            f"{TerminalColors.SYSTEM}{'SEARCHING':<12}"
                            f"{TerminalColors.RESET}"
                        )
                        # Print WAITING row in terminal table
                        print(
                            f"{symbol:<11} {status_text} {formatted_price:<13} "
                            f"{formatted_target:<13} {'---':<10} "
                            f"{position['count']}/{maximum_buy_attempts:<8}"
                        )
                        # Append WAITING row to dashboard positions list
                        dashboard_positions.append(
                            {
                                "symbol": symbol,
                                "status": "SEARCHING",
                                "price": formatted_price,
                                "target_or_avg": formatted_target,
                                "pnl_percent": "---",
                                "buys": f"{position['count']}/{maximum_buy_attempts}",
                            }
                        )

                        # Trigger initial simulated buy if price is at or below threshold and wallet has funds
                        if (
                            current_price <= buy_threshold
                            and self.portfolio.wallet_balance >= order_amount_usd
                        ):
                            # Deduct simulated order cost from wallet cash
                            self.portfolio.wallet_balance -= order_amount_usd
                            # Calculate simulated coins purchased at current price
                            purchased_coins = order_amount_usd / current_price
                            # Update position state to HOLDING with initial entry metrics
                            position["status"] = "HOLDING"
                            position["coins"] = purchased_coins
                            position["total_cost"] = order_amount_usd
                            position["last_price"] = current_price
                            position["count"] = 1
                            entry_note = "Initial Simulated Entry"
                            # Persist simulated buy to CSV log
                            self.storage.append_trade_record(
                                symbol=symbol,
                                side="SIM_BUY",
                                coin_amount=purchased_coins,
                                execution_price=current_price,
                                wallet_after=self.portfolio.wallet_balance,
                                note_text=entry_note,
                            )
                            # Record simulated buy in recent terminal activity feed
                            self.portfolio.record_activity(
                                side="SIM_BUY",
                                symbol=symbol,
                                execution_price=current_price,
                                note_text=entry_note,
                            )

                    # Handle symbol when currently in HOLDING state
                    elif position["status"] == "HOLDING":
                        # Extract position quantities, cost basis, last buy price, and buy count
                        coin_quantity = float(position["coins"])
                        total_cost_basis = float(position["total_cost"])
                        last_buy_price = float(position["last_price"])
                        buy_count = int(position["count"])

                        # Compute average cost per coin for the open position
                        average_cost = (
                            total_cost_basis / coin_quantity
                            if coin_quantity > 0
                            else current_price
                        )
                        # Compute current market value and floating unrealized P/L in USD
                        current_market_value = coin_quantity * current_price
                        unrealized_usd = current_market_value - total_cost_basis
                        total_unrealized_usd += unrealized_usd

                        # Compute percentage profit/loss against average cost basis
                        current_profit_percent = (
                            ((current_price - average_cost) / average_cost) * 100.0
                            if average_cost > 0
                            else 0.0
                        )
                        # Compute percentage drop from last buy price for re-buy evaluation
                        drop_since_last_buy = (
                            ((last_buy_price - current_price) / last_buy_price) * 100.0
                            if last_buy_price > 0
                            else 0.0
                        )

                        # Choose green color for positive/zero P/L or red for negative P/L
                        if current_profit_percent >= 0:
                            percent_color = TerminalColors.MONEY
                        else:
                            percent_color = TerminalColors.SELL

                        # Format average cost, HOLDING status label, and signed P/L percentage
                        formatted_average = f"${average_cost:,.4f}"
                        status_text = (
                            f"{TerminalColors.MONEY}{'HOLDING':<12}"
                            f"{TerminalColors.RESET}"
                        )
                        formatted_pnl = f"{current_profit_percent:>+6.2f}%"
                        # Print HOLDING row in terminal table
                        print(
                            f"{symbol:<11} {status_text} {formatted_price:<13} "
                            f"{formatted_average:<13} "
                            f"{percent_color}{formatted_pnl:<10}{TerminalColors.RESET} "
                            f"{buy_count}/{maximum_buy_attempts:<8}"
                        )
                        # Append HOLDING row to dashboard positions list
                        dashboard_positions.append(
                            {
                                "symbol": symbol,
                                "status": "HOLDING",
                                "price": formatted_price,
                                "target_or_avg": formatted_average,
                                "pnl_percent": f"{current_profit_percent:+.2f}%",
                                "buys": f"{buy_count}/{maximum_buy_attempts}",
                            }
                        )

                        # Trigger simulated re-buy if drop threshold is met, buy limit not reached, and cash allows
                        if (
                            drop_since_last_buy >= rebuy_drop_percent
                            and buy_count < maximum_buy_attempts
                            and self.portfolio.wallet_balance >= order_amount_usd
                        ):
                            # Deduct re-buy order cost from wallet cash
                            self.portfolio.wallet_balance -= order_amount_usd
                            # Calculate additional coins purchased at current price
                            additional_coins = order_amount_usd / current_price
                            # Update accumulated coins, total cost, last buy price, and buy count
                            position["coins"] = coin_quantity + additional_coins
                            position["total_cost"] = total_cost_basis + order_amount_usd
                            position["last_price"] = current_price
                            position["count"] = buy_count + 1
                            rebuy_note = f"Simulated Re-buy #{position['count']}"
                            # Persist simulated re-buy to CSV log
                            self.storage.append_trade_record(
                                symbol=symbol,
                                side="SIM_BUY",
                                coin_amount=additional_coins,
                                execution_price=current_price,
                                wallet_after=self.portfolio.wallet_balance,
                                note_text=rebuy_note,
                            )
                            # Record simulated re-buy in recent terminal activity feed
                            self.portfolio.record_activity(
                                side="SIM_BUY",
                                symbol=symbol,
                                execution_price=current_price,
                                note_text=rebuy_note,
                            )

                        # Trigger simulated sell if current profit percentage meets or exceeds profit target
                        elif current_profit_percent >= profit_target_percent:
                            # Add full position market value back to wallet cash
                            self.portfolio.wallet_balance += current_market_value
                            sell_note = "Simulated Profit Target Hit"
                            # Persist simulated sell to CSV log
                            self.storage.append_trade_record(
                                symbol=symbol,
                                side="SIM_SELL",
                                coin_amount=coin_quantity,
                                execution_price=current_price,
                                wallet_after=self.portfolio.wallet_balance,
                                note_text=sell_note,
                            )
                            # Record simulated sell in recent terminal activity feed
                            self.portfolio.record_activity(
                                side="SIM_SELL",
                                symbol=symbol,
                                execution_price=current_price,
                                note_text=sell_note,
                            )
                            # Reset position back to WAITING after selling
                            self.portfolio.positions_state[symbol] = (
                                self.portfolio._empty_position()
                            )

                # Load recent trades from CSV for the status snapshot
                recent_trades = self.storage.load_recent_trades()
                # Write updated JSON status snapshot for the Flask dashboard
                self.storage.write_status_snapshot(
                    wallet_cash=self.portfolio.wallet_balance,
                    realized_profit_loss=realized_profit_loss,
                    unrealized_profit_loss=total_unrealized_usd,
                    base_currency=base_currency,
                    check_interval_seconds=check_interval_seconds,
                    position_rows=dashboard_positions,
                    recent_trades=recent_trades,
                )

                # Print recent activity section if any activity entries exist
                if self.portfolio.recent_activity_messages:
                    print(f"\n{TerminalColors.HEADER}RECENT ACTIVITY:{TerminalColors.RESET}")
                    for activity_line in self.portfolio.recent_activity_messages:
                        print(f"  {activity_line}")

                # Print countdown refresh notice before sleeping
                print(
                    f"\n{TerminalColors.SYSTEM}Refreshing in {check_interval_seconds} seconds..."
                    f"{TerminalColors.RESET}"
                )
                # Sleep until next check interval while remaining interruptible by Ctrl+C
                self._sleep_until_next_cycle(check_interval_seconds)

        # Print clean shutdown message and exit normally when Ctrl+C is pressed
        except KeyboardInterrupt:
            print(
                f"\n{TerminalColors.SYSTEM}Simulation stopped cleanly by user."
                f"{TerminalColors.RESET}"
            )


# Run SimulationEngine loop when script is executed directly
if __name__ == "__main__":
    engine = SimulationEngine()
    engine.execute_loop()
