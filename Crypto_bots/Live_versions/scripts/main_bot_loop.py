# =================================================================================
# Date: 2026-01-05
# Script Name: main_bot_loop.py
# Author: omegazyph
# Updated: 2026-12-29
# Description:
#    Automated trading loop for Crypto.com using 15-minute Bollinger Bands,
#    trailing buy bounces, take-profit cap, trailing stop sells, hard
#    stop-loss protection with round-trip spot fee deduction, and a
#    configurable stop-loss cooldown circuit breaker. Organizes standard
#    library and third-party imports inside classes, reads configuration values
#    dynamically from config.json, restores positions and cooldown history from
#    live_trade_log.csv on startup, prevents Windows sleep while running, and
#    renders a column-aligned, color-coded terminal dashboard with RAM logs.
#
# Project Folder Structure:
#    Crypto_Bot_Project/
#    ├── .env
#    ├── config.json
#    ├── live_trade_log.csv
#    ├── error_log.csv
#    └── src/
#        └── main_bot_loop.py
# =================================================================================


class StandardLibraryImports:
    """Container class holding Python standard library imports."""

    # Standard library module for reading and writing CSV trade and error log files
    import csv

    # Standard library module for calling Windows dynamic-link library functions
    import ctypes

    # Standard library module for parsing and loading JSON data from config.json
    import json

    # Standard library module for operating system checks, console clearing, and file sync
    import os

    # Standard library module for timestamps, date formatting, and loop sleep delays
    import time

    # Standard library module for parsing timestamps when restoring cooldown state
    from datetime import datetime

    # Path class for constructing cross-platform file and directory paths cleanly
    from pathlib import Path


class ThirdPartyLibraryImports:
    """Container class holding external third-party library imports."""

    # CCXT exchange library used to connect to Crypto.com and place market orders
    import ccxt

    # Pandas library for building OHLCV candle tables and rolling indicators
    import pandas as pd

    # Colorama foreground color constant for bright terminal text
    # Colorama style constant for bright and reset terminal formatting
    # Colorama initialization helper for enabling ANSI color sequences
    from colorama import Fore, Style, init

    # Dotenv loader function for reading secrets and API keys from .env
    from dotenv import load_dotenv


# Initialize Colorama so bright ANSI foreground colors render in the terminal
ThirdPartyLibraryImports.init(autoreset=True, strip=False)

# --- WINDOWS POWER MANAGEMENT CONSTANTS ---
# EXECUTION_STATE_CONTINUOUS keeps the requested power state active until changed
EXECUTION_STATE_CONTINUOUS = 0x80000000
# EXECUTION_STATE_SYSTEM_REQUIRED prevents Windows from entering automatic sleep
EXECUTION_STATE_SYSTEM_REQUIRED = 0x00000001

# --- DIRECTORY AND ENVIRONMENT PATHS ---
# Resolve the current script path and step up two directories to reach the project root
current_script_path = StandardLibraryImports.Path(__file__).resolve()
project_root_directory = current_script_path.parent.parent
environment_file_path = project_root_directory / ".env"

# Load environment variables from the .env file located in the project root folder
ThirdPartyLibraryImports.load_dotenv(dotenv_path=environment_file_path)


class InterfaceColors:
    """Centralized bright terminal color constants for dashboard and log lines."""

    HEADER_CYAN = (
        ThirdPartyLibraryImports.Fore.CYAN + ThirdPartyLibraryImports.Style.BRIGHT
    )
    SUCCESS_GREEN = (
        ThirdPartyLibraryImports.Fore.GREEN + ThirdPartyLibraryImports.Style.BRIGHT
    )
    WARNING_YELLOW = (
        ThirdPartyLibraryImports.Fore.YELLOW + ThirdPartyLibraryImports.Style.BRIGHT
    )
    DANGER_RED = (
        ThirdPartyLibraryImports.Fore.RED + ThirdPartyLibraryImports.Style.BRIGHT
    )
    INFO_BLUE = (
        ThirdPartyLibraryImports.Fore.BLUE + ThirdPartyLibraryImports.Style.BRIGHT
    )
    RESET_STYLE = ThirdPartyLibraryImports.Style.RESET_ALL


class WindowsPowerManager:
    """Manages Windows sleep prevention and restoration while the bot runs."""

    @staticmethod
    def prevent_system_sleep():
        """Prevents Windows from sleeping while the automated trading loop is active."""
        if StandardLibraryImports.os.name == "nt":
            try:
                StandardLibraryImports.ctypes.windll.kernel32.SetThreadExecutionState(
                    EXECUTION_STATE_SYSTEM_REQUIRED | EXECUTION_STATE_CONTINUOUS
                )
            except OSError as error_message:
                print(f"Power Management Warning (Prevent Sleep): {error_message}")

    @staticmethod
    def allow_system_sleep():
        """Restores default Windows sleep behavior when exiting the trading loop."""
        if StandardLibraryImports.os.name == "nt":
            try:
                StandardLibraryImports.ctypes.windll.kernel32.SetThreadExecutionState(
                    EXECUTION_STATE_CONTINUOUS
                )
            except OSError as error_message:
                print(f"Power Management Warning (Allow Sleep): {error_message}")


class ConsoleDisplayManager:
    """Handles terminal clearing and console output helpers."""

    @staticmethod
    def clear_terminal_screen():
        """Clears the console screen on Windows or POSIX systems before redrawing."""
        if StandardLibraryImports.os.name == "nt":
            StandardLibraryImports.os.system("cls")
        else:
            StandardLibraryImports.os.system("clear")


class WorkspacePaths:
    """Resolves project file paths and loads JSON trading settings."""

    @staticmethod
    def get_required_file_paths():
        """Returns paths for config.json, live_trade_log.csv, and error_log.csv."""
        configuration_file_path = project_root_directory / "config.json"
        trading_activity_log_path = project_root_directory / "live_trade_log.csv"
        error_log_path = project_root_directory / "error_log.csv"
        return configuration_file_path, trading_activity_log_path, error_log_path

    @staticmethod
    def load_trading_configuration():
        """Reads and parses global settings and trading pairs from config.json."""
        configuration_path, _, _ = WorkspacePaths.get_required_file_paths()
        with open(configuration_path, mode="r", encoding="utf-8") as configuration_file:
            return StandardLibraryImports.json.load(configuration_file)


class StopLossCooldownManager:
    """Tracks stop-loss timestamps and enforces a buy cooldown circuit breaker."""

    def __init__(self):
        """Initializes an empty list of epoch timestamps for stop-loss exits."""
        self.stop_loss_timestamps = []

    def record_stop_loss(self, epoch_timestamp=None):
        """Records a stop-loss exit timestamp in Unix epoch seconds."""
        timestamp_value = (
            StandardLibraryImports.time.time()
            if epoch_timestamp is None
            else float(epoch_timestamp)
        )
        self.stop_loss_timestamps.append(timestamp_value)

    def prune_expired(self, cooldown_hours):
        """Removes stop-loss timestamps older than the configured cooldown window."""
        window_seconds = max(0.0, float(cooldown_hours)) * 3600.0
        cutoff_time = StandardLibraryImports.time.time() - window_seconds
        self.stop_loss_timestamps = [
            ts for ts in self.stop_loss_timestamps if ts >= cutoff_time
        ]

    def get_status(self, enabled, cooldown_hours, trigger_count):
        """Returns (is_active, remaining_seconds, recent_count) for the cooldown."""
        self.prune_expired(cooldown_hours)
        recent_count = len(self.stop_loss_timestamps)

        if not enabled or trigger_count <= 0:
            return False, 0.0, recent_count

        if recent_count < trigger_count:
            return False, 0.0, recent_count

        # Cooldown expires once the oldest stop-loss inside the trigger set ages out
        relevant_timestamps = sorted(self.stop_loss_timestamps)[-trigger_count:]
        window_seconds = max(0.0, float(cooldown_hours)) * 3600.0
        expiration_time = relevant_timestamps[0] + window_seconds
        remaining_seconds = expiration_time - StandardLibraryImports.time.time()

        if remaining_seconds > 0:
            return True, remaining_seconds, recent_count

        return False, 0.0, recent_count


class TradeLogManager:
    """Handles recording trades, rotating error logs, and restoring portfolio state."""

    @staticmethod
    def record_successful_trade(symbol, side, amount, price, remaining_balance, note):
        """Appends a completed buy or sell transaction to live_trade_log.csv."""
        _, log_path, _ = WorkspacePaths.get_required_file_paths()
        time_full = StandardLibraryImports.time.strftime("%Y-%m-%d %H:%M:%S")
        file_exists = StandardLibraryImports.os.path.isfile(log_path)

        with open(log_path, mode="a", newline="", encoding="utf-8") as csv_file:
            writer = StandardLibraryImports.csv.writer(csv_file)

            # Write column headers once when creating a new trade log file
            if not file_exists:
                writer.writerow(
                    ["Timestamp", "Symbol", "Side", "Amount", "Price", "Wallet", "Note"]
                )

            writer.writerow(
                [
                    time_full,
                    symbol,
                    side,
                    f"{amount:.8f}",
                    f"{price:.8f}",
                    f"{remaining_balance:.2f}",
                    note,
                ]
            )

            # Flush Python buffers and sync to disk so trade history is saved safely
            csv_file.flush()
            StandardLibraryImports.os.fsync(csv_file.fileno())

    @staticmethod
    def record_error_to_log(error_type, error_message):
        """Appends sanitized runtime errors to error_log.csv and keeps the newest 50."""
        _, _, error_log_path = WorkspacePaths.get_required_file_paths()
        time_stamp = StandardLibraryImports.time.strftime("%Y-%m-%d %H:%M:%S")
        file_exists = StandardLibraryImports.os.path.isfile(error_log_path)

        # Collapse multi-line exchange payloads into a single clean line
        message_string = str(error_message).strip()
        if "cryptocom {" in message_string or message_string.startswith("{"):
            lines_flattened = " ".join(message_string.splitlines())
            clean_message = " ".join(lines_flattened.split())
        else:
            clean_message = message_string.split("\n")[0]

        # Cap message length so error_log.csv stays compact and readable
        if len(clean_message) > 200:
            clean_message = clean_message[:197] + "..."

        try:
            with open(error_log_path, mode="a", newline="", encoding="utf-8") as csv_file:
                writer = StandardLibraryImports.csv.writer(csv_file)
                if not file_exists:
                    writer.writerow(["Timestamp", "Error Type", "Message"])
                writer.writerow([time_stamp, error_type, clean_message])

            # Keep only the header row and the 50 most recent error rows
            if StandardLibraryImports.os.path.exists(error_log_path):
                with open(error_log_path, mode="r", encoding="utf-8") as csv_file:
                    lines = list(StandardLibraryImports.csv.reader(csv_file))

                if len(lines) > 51:
                    header = lines[0]
                    new_data = lines[-50:]
                    with open(
                        error_log_path, mode="w", newline="", encoding="utf-8"
                    ) as new_error_file:
                        writer = StandardLibraryImports.csv.writer(new_error_file)
                        writer.writerow(header)
                        writer.writerows(new_data)
        except OSError as log_write_error:
            print(f"Error Log Write Failed: {log_write_error}")

    @staticmethod
    def get_recent_activity_from_csv():
        """Reads up to the last 10 trade rows from live_trade_log.csv with colors."""
        _, log_path, _ = WorkspacePaths.get_required_file_paths()
        recent_lines = []

        if not StandardLibraryImports.os.path.isfile(log_path):
            return recent_lines

        try:
            with open(log_path, mode="r", encoding="utf-8") as file:
                reader = list(StandardLibraryImports.csv.reader(file))
                if len(reader) <= 1:
                    return recent_lines

                data_rows = reader[1:]
                for row in data_rows[-10:]:
                    # Keep both the date and time from the CSV timestamp column
                    timestamp = row[0].strip()
                    symbol = row[1]
                    side = row[2]
                    note = row[6]

                    # Color-code each historical trade line based on action or exit reason
                    if "Stop Loss" in note:
                        line_color = InterfaceColors.DANGER_RED
                    elif "Trailing Stop" in note or "Take Profit" in note:
                        line_color = InterfaceColors.SUCCESS_GREEN
                    elif "BUY" in side:
                        line_color = InterfaceColors.WARNING_YELLOW
                    else:
                        line_color = InterfaceColors.RESET_STYLE

                    # Prepend so newest entries show first in the dashboard list
                    recent_lines.insert(
                        0,
                        f"{line_color}[{timestamp}] {side:<10} {symbol} {note}{InterfaceColors.RESET_STYLE}",
                    )
        except (OSError, IndexError, ValueError) as error_message:
            print(f"Activity Log Error: {error_message}")
            TradeLogManager.record_error_to_log("Activity_LOG", f"{error_message!s}")

        return recent_lines

    @staticmethod
    def restore_portfolio_from_log(cooldown_manager=None, cooldown_hours=6.0):
        """Reconstructs HOLDING states and recent stop-loss cooldown history from CSV."""
        _, log_path, _ = WorkspacePaths.get_required_file_paths()
        active_holdings = {}

        if not StandardLibraryImports.os.path.isfile(log_path):
            return active_holdings

        cutoff_epoch = StandardLibraryImports.time.time() - (
            max(0.0, float(cooldown_hours)) * 3600.0
        )

        try:
            with open(log_path, mode="r", encoding="utf-8") as file:
                reader = StandardLibraryImports.csv.DictReader(file)
                for row in reader:
                    symbol = row["Symbol"].strip()
                    side = row["Side"].strip()
                    price = float(row["Price"])
                    amount = float(row["Amount"])
                    note = row.get("Note", "").strip()
                    timestamp_str = row.get("Timestamp", "").strip()

                    if side == "LIVE_BUY":
                        if symbol not in active_holdings:
                            active_holdings[symbol] = {
                                "status": "HOLDING",
                                "coins": 0.0,
                                "total_cost": 0.0,
                                "highest_seen": 0.0,
                                "lowest_seen_price": float("inf"),
                            }
                        active_holdings[symbol]["status"] = "HOLDING"
                        active_holdings[symbol]["coins"] += amount
                        active_holdings[symbol]["total_cost"] += amount * price
                    elif side == "LIVE_SELL":
                        # Reset position state back to WAITING after a completed sell
                        active_holdings[symbol] = {
                            "status": "WAITING",
                            "coins": 0.0,
                            "total_cost": 0.0,
                            "highest_seen": 0.0,
                            "lowest_seen_price": float("inf"),
                        }

                        if cooldown_manager is not None and "Stop Loss" in note:
                            try:
                                parsed_time = StandardLibraryImports.datetime.strptime(
                                    timestamp_str, "%Y-%m-%d %H:%M:%S"
                                )
                                event_epoch = parsed_time.timestamp()
                                if event_epoch >= cutoff_epoch:
                                    cooldown_manager.record_stop_loss(event_epoch)
                            except ValueError:
                                pass
        except (OSError, KeyError, ValueError) as error_message:
            TradeLogManager.record_error_to_log("RESTORE_ERROR", f"{error_message!s}")

        return active_holdings


class MarketIndicatorCalculator:
    """Calculates technical indicators from exchange candle history."""

    @staticmethod
    def calculate_bollinger_bands(
        exchange, symbol, timeframe="15m", window=20, multiplier=2.5
    ):
        """Fetches candles and returns the latest lower band, upper band, and close price."""
        try:
            ohlcv = exchange.fetch_ohlcv(symbol, timeframe)
            dataframe = ThirdPartyLibraryImports.pd.DataFrame(
                ohlcv, columns=["timestamp", "open", "high", "low", "close", "volume"]
            )
            dataframe["sma"] = dataframe["close"].rolling(window=window).mean()
            dataframe["std"] = dataframe["close"].rolling(window=window).std()
            dataframe["upper"] = dataframe["sma"] + (dataframe["std"] * multiplier)
            dataframe["lower"] = dataframe["sma"] - (dataframe["std"] * multiplier)
            latest = dataframe.iloc[-1]
            return latest["lower"], latest["upper"], latest["close"]
        except ThirdPartyLibraryImports.ccxt.BaseError as error_message:
            print(f"Bollinger Band Exchange Error: {error_message}")
            TradeLogManager.record_error_to_log("Bollinger Band Error", f"{error_message!s}")
            return None, None, None
        except (KeyError, IndexError, ValueError) as error_message:
            print(f"Bollinger Band Data Error: {error_message}")
            TradeLogManager.record_error_to_log("Bollinger Band Error", f"{error_message!s}")
            return None, None, None


class OrderExecutionHandler:
    """Handles market sell orders, trade logging, and position state resets."""

    @staticmethod
    def execute_market_sell(
        exchange_client,
        active_symbol,
        base_asset,
        state,
        available_usd_cash,
        fallback_price,
        note_text,
        error_tag,
        line_color,
        recent_activity_ram,
        cooldown_manager=None,
    ):
        """Submits a market sell order for a held position, logs the fill, and resets state."""
        execution_price = None

        try:
            # Prefer live exchange free balance when available, falling back to tracked coins
            wallet_balance = exchange_client.fetch_balance()
            actual_available_coins = wallet_balance.get(base_asset, {}).get("free", 0.0)

            if actual_available_coins > 0:
                sell_quantity = actual_available_coins
            else:
                sell_quantity = state["coins"]

            exchange_client.load_markets()
            sell_quantity = float(
                exchange_client.amount_to_precision(active_symbol, sell_quantity)
            )

            order = exchange_client.create_market_sell_order(active_symbol, sell_quantity)
            raw_order_price = order.get("price")
            raw_order_average = order.get("average")

            if raw_order_price is not None and float(raw_order_price) > 0:
                execution_price = float(raw_order_price)
            elif raw_order_average is not None and float(raw_order_average) > 0:
                execution_price = float(raw_order_average)
            elif fallback_price is not None and float(fallback_price) > 0:
                execution_price = float(fallback_price)
            else:
                # Fetch current ticker last price as a final backup if order payload omits price
                ticker_data = exchange_client.fetch_ticker(active_symbol)
                last_ticker_price = ticker_data.get("last")
                if last_ticker_price is not None and float(last_ticker_price) > 0:
                    execution_price = float(last_ticker_price)

        except ThirdPartyLibraryImports.ccxt.BaseError as error_message:
            TradeLogManager.record_error_to_log(
                error_tag, f"[{active_symbol}] {error_message!s}"
            )
            print(f"{error_tag} Error for {active_symbol}: {error_message}")
            return False

        # Reset position tracking state back to WAITING after the sell completes
        state["status"] = "WAITING"
        state["coins"] = 0.0
        state["total_cost"] = 0.0
        state["highest_seen"] = 0.0
        state["lowest_seen_price"] = float("inf")

        if cooldown_manager is not None and (
            error_tag == "STOP_LOSS" or "Stop Loss" in note_text
        ):
            cooldown_manager.record_stop_loss()

        if execution_price is not None and execution_price > 0:
            TradeLogManager.record_successful_trade(
                active_symbol,
                "LIVE_SELL",
                sell_quantity,
                execution_price,
                available_usd_cash + (sell_quantity * execution_price),
                note_text,
            )
        else:
            # Record an error if no valid price could be resolved for CSV logging
            TradeLogManager.record_error_to_log(
                "CSV_LOG_PRICE",
                f"[{active_symbol}] Sold {sell_quantity} but no valid price was available for live_trade_log.csv",
            )

        # Include both date and time so live RAM entries match CSV log entries
        timestamp = StandardLibraryImports.time.strftime("%Y-%m-%d %H:%M:%S")
        recent_activity_ram.insert(
            0,
            f"{line_color}[{timestamp}] LIVE_SELL   {active_symbol} {note_text}{InterfaceColors.RESET_STYLE}",
        )
        del recent_activity_ram[10:]
        return True


def parse_fee_percentage(fee_value, setting_name):
    """Validates and converts a fee percentage setting to float using TypeError on invalid type."""
    if isinstance(fee_value, bool) or not isinstance(fee_value, (int, float)):
        raise TypeError(
            f"{setting_name} in config.json must be a number, got {type(fee_value).__name__}."
        )

    parsed_fee = float(fee_value)
    if parsed_fee < 0.0:
        raise ValueError(f"{setting_name} in config.json cannot be negative.")

    return parsed_fee


def get_order_fee_rate(order_type_setting, maker_fee_percentage, taker_fee_percentage):
    """Returns decimal fee rate for a single side without silent fallback defaults."""
    if not isinstance(order_type_setting, str):
        raise TypeError(
            f"Order type setting in config.json must be a string, got {type(order_type_setting).__name__}."
        )

    normalized_order_type = order_type_setting.strip().lower()
    if normalized_order_type == "limit":
        return maker_fee_percentage / 100.0
    if normalized_order_type == "market":
        return taker_fee_percentage / 100.0

    raise ValueError(f"Unsupported order type in config.json: {order_type_setting}")


def run_trading_engine():
    """Runs the main monitoring, entry/exit evaluation, and terminal dashboard loop."""
    WindowsPowerManager.prevent_system_sleep()

    exchange_client = ThirdPartyLibraryImports.ccxt.cryptocom(
        {
            "apiKey": StandardLibraryImports.os.getenv("CRYPTO_COM_KEY"),
            "secret": StandardLibraryImports.os.getenv("CRYPTO_COM_SECRET"),
            "enableRateLimit": True,
        }
    )

    settings = WorkspacePaths.load_trading_configuration()
    initial_global = settings["global_settings"]
    cooldown_manager = StopLossCooldownManager()
    current_portfolio = TradeLogManager.restore_portfolio_from_log(
        cooldown_manager=cooldown_manager,
        cooldown_hours=initial_global.get("stop_loss_cooldown_hours", 6.0),
    )
    recent_activity_ram = TradeLogManager.get_recent_activity_from_csv()

    while True:
        try:
            trading_pairs_list = settings["trading_pairs"]
            global_settings = settings["global_settings"]

            trade_dollar_amount = global_settings["trade_dollar_amount"]
            check_interval_seconds = global_settings["check_interval_seconds"]
            maker_fee_percentage = parse_fee_percentage(
                global_settings["maker_fee_percentage"], "maker_fee_percentage"
            )
            taker_fee_percentage = parse_fee_percentage(
                global_settings["taker_fee_percentage"], "taker_fee_percentage"
            )
            entry_order_type = global_settings["entry_order_type"]
            exit_order_type = global_settings["exit_order_type"]
            trailing_stop_enabled = global_settings["trailing_stop_enabled"]
            max_open_positions = global_settings["max_open_positions"]
            trailing_buy_percentage = global_settings["trailing_buy_percentage"]
            bollinger_band_multiplier = global_settings["bollinger_band_multiplier"]
            safety_net = global_settings["safety_net"]
            take_profit_pct = global_settings["take_profit_pct"]
            stop_loss_enabled = global_settings["stop_loss_enabled"]
            stop_loss_pct = global_settings["stop_loss_pct"]
            trailing_stop_percentage = global_settings["trailing_stop_pct"]
            stop_loss_cooldown_enabled = bool(
                global_settings.get("stop_loss_cooldown_enabled", True)
            )
            stop_loss_cooldown_hours = float(
                global_settings.get("stop_loss_cooldown_hours", 6.0)
            )
            stop_loss_cooldown_trigger_count = int(
                global_settings.get("stop_loss_cooldown_trigger_count", 2)
            )

            entry_fee_rate = get_order_fee_rate(
                entry_order_type, maker_fee_percentage, taker_fee_percentage
            )
            exit_fee_rate = get_order_fee_rate(
                exit_order_type, maker_fee_percentage, taker_fee_percentage
            )

            cooldown_active, cooldown_remaining_sec, recent_stop_losses = (
                cooldown_manager.get_status(
                    enabled=stop_loss_cooldown_enabled,
                    cooldown_hours=stop_loss_cooldown_hours,
                    trigger_count=stop_loss_cooldown_trigger_count,
                )
            )

            # Fetch total settled USD and instant USD credit available for new buy orders
            balance_response = exchange_client.fetch_balance()
            settled_usd = balance_response.get("total", {}).get("USD", 0.0)
            instant_credit = balance_response.get("total", {}).get("USD-CREDIT", 0.0)
            available_usd_cash = float(settled_usd + instant_credit)

            total_unrealized_profit_loss = 0.0
            dashboard_data_rows = []
            insufficient_funds_warning_active = False
            max_positions_warning_active = False
            cooldown_blocked_buy_attempt = False

            for pair_info in trading_pairs_list:
                if not pair_info.get("enabled", True):
                    continue

                symbol = pair_info["symbol"]
                base_asset = symbol.split("/")[0]
                active_symbol = f"{base_asset}/USD"

                lower_band, upper_band, current_price = (
                    MarketIndicatorCalculator.calculate_bollinger_bands(
                        exchange_client,
                        active_symbol,
                        multiplier=bollinger_band_multiplier,
                    )
                )

                # Skip this pair on the current pass if candle data could not be retrieved
                if lower_band is None:
                    continue

                # Initialize tracking state for symbols not yet in current_portfolio
                if active_symbol not in current_portfolio:
                    current_portfolio[active_symbol] = {
                        "status": "WAITING",
                        "coins": 0.0,
                        "total_cost": 0.0,
                        "highest_seen": 0.0,
                        "lowest_seen_price": float("inf"),
                    }

                state = current_portfolio[active_symbol]

                # --- WAITING STATE: WATCH FOR LOWER BAND DIP AND TRAILING BUY BOUNCE ---
                if state["status"] == "WAITING":
                    # Pad current price and buy target so columns stay aligned across rows
                    price_text = f"${current_price:,.4f}"
                    buy_text = f"BUY AT: ${lower_band:,.4f}"
                    details_column = f"{price_text:<18} {buy_text:<20}"
                    dashboard_data_rows.append(
                        f"{active_symbol:<10} "
                        f"{InterfaceColors.INFO_BLUE}{'SEARCHING':<15}{InterfaceColors.RESET_STYLE} "
                        f"{details_column:<39}"
                    )

                    # Record a new low when price is at or below the lower band and beats prior low
                    if (
                        current_price <= lower_band
                        and current_price < state.get("lowest_seen_price", float("inf"))
                    ):
                        state["lowest_seen_price"] = current_price

                    lowest_recorded_price = state.get("lowest_seen_price", float("inf"))
                    if lowest_recorded_price < float("inf"):
                        buy_trigger_level = lowest_recorded_price * (
                            1 + (trailing_buy_percentage / 100)
                        )

                        if trailing_stop_enabled and current_price >= buy_trigger_level:
                            coins_held = sum(
                                1
                                for position_state in current_portfolio.values()
                                if position_state["status"] == "HOLDING"
                            )

                            if cooldown_active:
                                cooldown_blocked_buy_attempt = True
                            elif coins_held >= max_open_positions:
                                max_positions_warning_active = True
                            elif available_usd_cash < trade_dollar_amount:
                                insufficient_funds_warning_active = True
                            else:
                                try:
                                    quantity_to_purchase = trade_dollar_amount / current_price
                                    order_response = exchange_client.create_market_buy_order(
                                        active_symbol, quantity_to_purchase
                                    )

                                    execution_price = (
                                        order_response.get("price")
                                        if order_response.get("price")
                                        else current_price
                                    )
                                    execution_quantity = (
                                        order_response.get("amount")
                                        if order_response.get("amount")
                                        else quantity_to_purchase
                                    )

                                    TradeLogManager.record_successful_trade(
                                        active_symbol,
                                        "LIVE_BUY",
                                        execution_quantity,
                                        execution_price,
                                        available_usd_cash - trade_dollar_amount,
                                        f"Trailing Buy: {trailing_buy_percentage}% bounce",
                                    )

                                    state["status"] = "HOLDING"
                                    state["coins"] = execution_quantity
                                    state["total_cost"] = execution_quantity * execution_price
                                    state["lowest_seen_price"] = float("inf")

                                    # Include both date and time so live RAM entries match CSV log entries
                                    timestamp = StandardLibraryImports.time.strftime(
                                        "%Y-%m-%d %H:%M:%S"
                                    )
                                    recent_activity_ram.insert(
                                        0,
                                        f"{InterfaceColors.WARNING_YELLOW}[{timestamp}] LIVE_BUY    {active_symbol} Trailing Buy: {trailing_buy_percentage}% bounce{InterfaceColors.RESET_STYLE}",
                                    )
                                    del recent_activity_ram[10:]

                                except ThirdPartyLibraryImports.ccxt.BaseError as error_message:
                                    print(f"Buy Error for {active_symbol}: {error_message}")
                                    TradeLogManager.record_error_to_log(
                                        "BUY_ORDER", f"[{active_symbol}] {error_message!s}"
                                    )

                # --- HOLDING STATE: MONITOR P/L, TAKE PROFIT CAP, STOP LOSS, AND TRAILING STOP ---
                elif state["status"] == "HOLDING":
                    average_entry = state["total_cost"] / state["coins"]
                    gross_current_value = state["coins"] * current_price
                    entry_fee_dollars = state["total_cost"] * entry_fee_rate
                    estimated_exit_fee_dollars = gross_current_value * exit_fee_rate
                    net_cost_basis = state["total_cost"] + entry_fee_dollars
                    net_current_value = gross_current_value - estimated_exit_fee_dollars
                    pnl_dollars = net_current_value - net_cost_basis
                    total_unrealized_profit_loss += pnl_dollars
                    pnl_pct = (pnl_dollars / net_cost_basis) * 100

                    # 1. Hard take-profit cap check when net profit reaches take_profit_pct
                    if pnl_pct >= take_profit_pct:
                        sold = OrderExecutionHandler.execute_market_sell(
                            exchange_client=exchange_client,
                            active_symbol=active_symbol,
                            base_asset=base_asset,
                            state=state,
                            available_usd_cash=available_usd_cash,
                            fallback_price=current_price,
                            note_text=f"Take Profit Hit: +{take_profit_pct}%",
                            error_tag="TAKE_PROFIT",
                            line_color=InterfaceColors.SUCCESS_GREEN,
                            recent_activity_ram=recent_activity_ram,
                            cooldown_manager=cooldown_manager,
                        )
                        if sold:
                            continue

                    # 2. Hard stop-loss check for severe net drawdowns
                    if stop_loss_enabled and pnl_pct <= -stop_loss_pct:
                        sold = OrderExecutionHandler.execute_market_sell(
                            exchange_client=exchange_client,
                            active_symbol=active_symbol,
                            base_asset=base_asset,
                            state=state,
                            available_usd_cash=available_usd_cash,
                            fallback_price=current_price,
                            note_text=f"Stop Loss Hit: -{stop_loss_pct}%",
                            error_tag="STOP_LOSS",
                            line_color=InterfaceColors.DANGER_RED,
                            recent_activity_ram=recent_activity_ram,
                            cooldown_manager=cooldown_manager,
                        )
                        if sold:
                            continue

                    # 3. Track peak price once price reaches upper band and net safety net profit
                    if (
                        current_price >= upper_band
                        and pnl_pct >= safety_net
                        and current_price > state.get("highest_seen", 0.0)
                    ):
                        state["highest_seen"] = current_price

                    # 4. Sell if price pulls back from the recorded peak by trailing_stop_pct
                    highest_price = state.get("highest_seen", 0.0)
                    if highest_price > 0:
                        sell_trigger_level = highest_price * (
                            1 - (trailing_stop_percentage / 100)
                        )

                        if trailing_stop_enabled and current_price <= sell_trigger_level:
                            sold = OrderExecutionHandler.execute_market_sell(
                                exchange_client=exchange_client,
                                active_symbol=active_symbol,
                                base_asset=base_asset,
                                state=state,
                                available_usd_cash=available_usd_cash,
                                fallback_price=current_price,
                                note_text=f"Trailing Stop Hit: {trailing_stop_percentage}% drop",
                                error_tag="SELL_ORDER",
                                line_color=InterfaceColors.SUCCESS_GREEN,
                                recent_activity_ram=recent_activity_ram,
                                cooldown_manager=cooldown_manager,
                            )
                            if sold:
                                continue

                    color = (
                        InterfaceColors.SUCCESS_GREEN
                        if pnl_pct >= 0
                        else InterfaceColors.DANGER_RED
                    )
                    # Pad average entry and sell target so P/L % aligns vertically across rows
                    avg_text = f"AVG: ${average_entry:,.4f}"
                    sell_text = f"SELL AT: ${upper_band:,.4f}"
                    details_column = f"{avg_text:<18} {sell_text:<22}"
                    dashboard_data_rows.append(
                        f"{active_symbol:<10} "
                        f"{InterfaceColors.SUCCESS_GREEN}{'HOLDING':<15}{InterfaceColors.RESET_STYLE} "
                        f"{details_column:<41}"
                        f"{color}{pnl_pct:>+6.2f}%"
                    )

            # Redraw the console dashboard for the completed cycle
            ConsoleDisplayManager.clear_terminal_screen()
            total_pnl_color = (
                InterfaceColors.SUCCESS_GREEN
                if total_unrealized_profit_loss >= 0
                else InterfaceColors.DANGER_RED
            )
            print(
                f"{InterfaceColors.HEADER_CYAN}==========================================================================="
            )
            print(
                f" {InterfaceColors.HEADER_CYAN}WAYNE'S SENTINEL LOOP | {StandardLibraryImports.time.strftime('%H:%M:%S')}"
            )
            print(
                f" {InterfaceColors.HEADER_CYAN}CASH: {InterfaceColors.RESET_STYLE}${available_usd_cash:.2f} | "
                f"{InterfaceColors.HEADER_CYAN}UNREALIZED P/L: {total_pnl_color}${total_unrealized_profit_loss:+.2f}{InterfaceColors.RESET_STYLE}"
            )
            print(
                f"{InterfaceColors.HEADER_CYAN}==========================================================================="
            )
            print(f"{'SYMBOL':<10} {'STATUS':<15} {'PRICE / AVG':<41} {'P/L %'}")
            print("-" * 75)
            for row in dashboard_data_rows:
                print(row)

            if cooldown_active:
                remaining_minutes = int(cooldown_remaining_sec // 60)
                rem_hours, rem_mins = divmod(remaining_minutes, 60)
                print(
                    f"\n{InterfaceColors.WARNING_YELLOW}* COOLDOWN ACTIVE: Buys paused "
                    f"({recent_stop_losses} stop-losses in {stop_loss_cooldown_hours:g}h). "
                    f"Resumes in {rem_hours}h {rem_mins}m."
                )
            elif cooldown_blocked_buy_attempt:
                print(
                    f"\n{InterfaceColors.WARNING_YELLOW}* COOLDOWN: New buy signal skipped while paused."
                )

            if max_positions_warning_active:
                print(
                    f"\n{InterfaceColors.WARNING_YELLOW}* ALERT: Max positions reached ({max_open_positions})."
                )

            if insufficient_funds_warning_active:
                print(
                    f"\n{InterfaceColors.WARNING_YELLOW}* ALERT: USD balance insufficient for trade."
                )

            if recent_activity_ram:
                print(f"\n{InterfaceColors.HEADER_CYAN}RECENT TRADES (FROM RAM):")
                for line in recent_activity_ram:
                    print(f" {line}")

            StandardLibraryImports.time.sleep(check_interval_seconds)

        except KeyboardInterrupt:
            # Restore Windows sleep settings on clean Ctrl+C exit
            WindowsPowerManager.allow_system_sleep()
            break
        except (
            ThirdPartyLibraryImports.ccxt.BaseError,
            OSError,
            KeyError,
            ValueError,
            TypeError,
        ) as error_message:
            print(
                f"\n{InterfaceColors.DANGER_RED}!!! CRITICAL LOOP ERROR: {error_message}"
            )
            TradeLogManager.record_error_to_log("CRITICAL", f"{error_message!s}")
            print(f"{InterfaceColors.WARNING_YELLOW}Re-attempting in 10 seconds...")
            StandardLibraryImports.time.sleep(10)


if __name__ == "__main__":
    run_trading_engine()
