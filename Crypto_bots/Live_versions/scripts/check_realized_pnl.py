# =================================================================================
# Date: 2026-01-05
# Script Name: check_realized_pnl.py
# Author: omegazyph
# Updated: 2026-12-15
# Description:
#    On-demand standalone script to safely read live_trade_log.csv from the
#    project root directory, calculate closed-position profit and loss using
#    first-in, first-out buy lot allocation with spot maker/taker fees from
#    config.json, and display lifetime realized profit and loss metrics with
#    trade timestamps, exit notes, color-coded rows, and win/loss counts.
#
# Project Folder Structure:
#    Crypto_Bot_Project/
#    ├── .env
#    ├── config.json
#    ├── live_trade_log.csv
#    ├── error_log.csv
#    └── src/
#        └── check_realized_pnl.py
# =================================================================================


class StandardLibraryImports:
    """Container class holding Python standard library imports."""

    # Standard library module for reading CSV rows from live_trade_log.csv
    import csv

    # Standard library module for parsing JSON configuration from config.json
    import json

    # Standard library module for checking file existence on disk
    import os

    # Path class for resolving project root and log file paths cleanly
    from pathlib import Path


class ThirdPartyLibraryImports:
    """Container class holding external third-party library imports."""

    # Colorama foreground color constant for bright terminal text
    # Colorama style constant for bright terminal text
    # Colorama initialization helper for enabling ANSI color output
    from colorama import Fore, Style, init


# Initialize Colorama for clean terminal feedback
ThirdPartyLibraryImports.init(autoreset=True, strip=False)

# Threshold used to discard microscopic floating-point remainders after FIFO matching
MINIMUM_LOT_EPSILON = 1e-12


class DisplayColors:
    """Centralized bright terminal color constants for ledger output."""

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
    RESET_STYLE = ThirdPartyLibraryImports.Style.RESET_ALL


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


def load_fee_rates(configuration_path):
    """Loads entry and exit spot fee rates directly from config.json with no defaults."""
    with open(configuration_path, mode="r", encoding="utf-8") as configuration_file:
        configuration_data = StandardLibraryImports.json.load(configuration_file)

    global_settings = configuration_data["global_settings"]
    maker_fee_percentage = parse_fee_percentage(
        global_settings["maker_fee_percentage"], "maker_fee_percentage"
    )
    taker_fee_percentage = parse_fee_percentage(
        global_settings["taker_fee_percentage"], "taker_fee_percentage"
    )
    entry_order_type = global_settings["entry_order_type"]
    exit_order_type = global_settings["exit_order_type"]

    entry_fee_rate = get_order_fee_rate(
        entry_order_type, maker_fee_percentage, taker_fee_percentage
    )
    exit_fee_rate = get_order_fee_rate(
        exit_order_type, maker_fee_percentage, taker_fee_percentage
    )
    return entry_fee_rate, exit_fee_rate


def calculate_lifetime_metrics():
    """Reads live_trade_log.csv once to calculate and print net realized gains."""
    # Step up two levels from src/check_realized_pnl.py to reach the project root
    current_script_path = StandardLibraryImports.Path(__file__).resolve()
    project_root_directory = current_script_path.parent.parent
    configuration_path = project_root_directory / "config.json"
    log_path = project_root_directory / "live_trade_log.csv"

    if not StandardLibraryImports.os.path.isfile(configuration_path):
        print(
            f"{DisplayColors.DANGER_RED}Error: config.json not found in {project_root_directory}{DisplayColors.RESET_STYLE}"
        )
        return

    if not StandardLibraryImports.os.path.isfile(log_path):
        print(
            f"{DisplayColors.DANGER_RED}Error: live_trade_log.csv not found in {project_root_directory}{DisplayColors.RESET_STYLE}"
        )
        return

    try:
        entry_fee_rate, exit_fee_rate = load_fee_rates(configuration_path)
    except (OSError, KeyError, ValueError, TypeError) as config_error:
        print(
            f"{DisplayColors.DANGER_RED}Error reading fee settings from config.json: {config_error}{DisplayColors.RESET_STYLE}"
        )
        return

    lifetime_profit_loss = 0.0
    completed_trades_count = 0
    winning_trades_count = 0
    losing_trades_count = 0
    unmatched_sells_count = 0
    running_buy_lots = {}

    print(
        f"\n{DisplayColors.HEADER_CYAN}=========================================================================================================================="
    )
    print(
        f" {DisplayColors.HEADER_CYAN}WAYNE'S SENTINEL LEDGER | CLOSED POSITIONS AUDIT (NET OF FEES)"
    )
    print(
        f"{DisplayColors.HEADER_CYAN}=========================================================================================================================="
    )
    print(
        f"{'DATE / TIME':<21} {'SYMBOL':<11} {'COST BASIS':<14} {'REVENUE':<14} {'NET P/L':<12} {'NOTE'}"
    )
    print("-" * 122)

    current_line_number = 1

    try:
        with open(log_path, mode="r", encoding="utf-8") as csv_file:
            reader = StandardLibraryImports.csv.DictReader(csv_file)

            for row_index, row in enumerate(reader, start=2):
                current_line_number = row_index

                # Skip completely blank lines in the CSV file
                if not row or all(
                    value is None or str(value).strip() == "" for value in row.values()
                ):
                    continue

                raw_timestamp = row.get("Timestamp")
                raw_symbol = row.get("Symbol")
                raw_side = row.get("Side")
                raw_price = row.get("Price")
                raw_amount = row.get("Amount")
                raw_note = row.get("Note")

                if (
                    raw_timestamp is None
                    or raw_symbol is None
                    or raw_side is None
                    or raw_price is None
                    or raw_amount is None
                ):
                    raise KeyError("Missing one or more required columns in CSV row")

                timestamp = raw_timestamp.strip()
                symbol = raw_symbol.strip()
                side = raw_side.strip()
                price = float(raw_price.strip())
                amount = float(raw_amount.strip())

                # Default to a dash when a sell row has an empty or missing Note field
                if raw_note is not None and raw_note.strip() != "":
                    trade_note = raw_note.strip()
                else:
                    trade_note = "-"

                if side == "LIVE_BUY":
                    if symbol not in running_buy_lots:
                        running_buy_lots[symbol] = []
                    running_buy_lots[symbol].append({"amount": amount, "price": price})

                elif side == "LIVE_SELL":
                    if symbol not in running_buy_lots or not running_buy_lots[symbol]:
                        unmatched_sells_count += 1
                        print(
                            f"{DisplayColors.WARNING_YELLOW}Warning (Line {current_line_number}): "
                            f"LIVE_SELL for {symbol} had no prior LIVE_BUY lot in log; skipping cost basis.{DisplayColors.RESET_STYLE}"
                        )
                        continue

                    gross_sell_revenue = amount * price
                    exit_fee_dollars = gross_sell_revenue * exit_fee_rate
                    net_sell_revenue = gross_sell_revenue - exit_fee_dollars

                    allocated_buy_cost = 0.0
                    allocated_entry_fees = 0.0
                    remaining_sell_amount = amount

                    # Match sell quantity against oldest open buy lots first (FIFO)
                    while (
                        remaining_sell_amount > MINIMUM_LOT_EPSILON
                        and running_buy_lots[symbol]
                    ):
                        oldest_buy = running_buy_lots[symbol][0]
                        matched_quantity = min(
                            oldest_buy["amount"], remaining_sell_amount
                        )
                        matched_gross_cost = matched_quantity * oldest_buy["price"]
                        matched_entry_fee = matched_gross_cost * entry_fee_rate

                        allocated_buy_cost += matched_gross_cost
                        allocated_entry_fees += matched_entry_fee
                        remaining_sell_amount -= matched_quantity
                        oldest_buy["amount"] -= matched_quantity

                        # Remove exhausted lots or lots down to floating-point dust
                        if oldest_buy["amount"] <= MINIMUM_LOT_EPSILON:
                            running_buy_lots[symbol].pop(0)

                    # If sell amount exceeded tracked buy lots, note the excess quantity
                    if remaining_sell_amount > MINIMUM_LOT_EPSILON:
                        print(
                            f"{DisplayColors.WARNING_YELLOW}Warning (Line {current_line_number}): "
                            f"LIVE_SELL for {symbol} exceeded tracked buy lots by {remaining_sell_amount:.8f}.{DisplayColors.RESET_STYLE}"
                        )

                    net_cost_basis = allocated_buy_cost + allocated_entry_fees
                    trade_profit_loss = net_sell_revenue - net_cost_basis
                    lifetime_profit_loss += trade_profit_loss
                    completed_trades_count += 1

                    # Color the entire row bright green for non-negative P/L or bright red for losses
                    if trade_profit_loss >= 0:
                        winning_trades_count += 1
                        row_color = DisplayColors.SUCCESS_GREEN
                    else:
                        losing_trades_count += 1
                        row_color = DisplayColors.DANGER_RED

                    formatted_profit_loss = f"${trade_profit_loss:+.2f}"
                    print(
                        f"{row_color}{timestamp:<21} {symbol:<11} ${net_cost_basis:<13.2f} "
                        f"${net_sell_revenue:<13.2f} {formatted_profit_loss:<12} {trade_note}{DisplayColors.RESET_STYLE}"
                    )

    except (OSError, KeyError, ValueError, TypeError) as error_message:
        print(
            f"{DisplayColors.DANGER_RED}Error parsing file on line {current_line_number}: {error_message}{DisplayColors.RESET_STYLE}"
        )
        return

    total_profit_loss_color = (
        DisplayColors.SUCCESS_GREEN
        if lifetime_profit_loss >= 0
        else DisplayColors.DANGER_RED
    )
    print(
        f"{DisplayColors.HEADER_CYAN}=========================================================================================================================="
    )
    print(f" Total Completed Trades Audited: {completed_trades_count}")
    print(
        f" Winning / Losing Closed Trades: {winning_trades_count} wins / {losing_trades_count} losses"
    )
    if unmatched_sells_count > 0:
        print(
            f" {DisplayColors.WARNING_YELLOW}Unmatched Sell Rows Skipped:   {unmatched_sells_count}{DisplayColors.RESET_STYLE}"
        )
    print(
        f" Net Lifetime Realized Profit:   {total_profit_loss_color}${lifetime_profit_loss:+.2f}{DisplayColors.RESET_STYLE}"
    )
    print(
        f"{DisplayColors.HEADER_CYAN}=========================================================================================================================="
    )


if __name__ == "__main__":
    calculate_lifetime_metrics()
