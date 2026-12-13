# ==============================================================================
# Date: 2026-12-12
# Script Name: flask_dashboard.py
# Author: omegazyph
# Date Updated: 2026-12-12
# Description: Read-only Flask web server that displays simulation status,
#              active pairs, configuration values, and CSV trade history.
# ==============================================================================

import csv
import json
from pathlib import Path
from typing import Any

from flask import Flask, Response, jsonify, render_template


def resolve_dashboard_paths() -> dict[str, Path]:
    """Return file paths relative to the simulation project folder."""
    script_path = Path(__file__).resolve()
    project_folder = script_path.parent.parent
    return {
        "templates_folder": project_folder / "templates",
        "configuration_file": project_folder / "configuration" / "configuration.json",
        "trading_log_file": project_folder / "data" / "trading_log.csv",
        "status_snapshot_file": project_folder / "data" / "simulation_status.json"
    }


def read_json_object(file_path: Path, default_data: dict[str, Any]) -> dict[str, Any]:
    """Safely read a JSON dictionary from disk."""
    if not file_path.exists():
        return default_data

    try:
        with file_path.open(mode="r", encoding="utf-8") as json_file:
            parsed_content = json.load(json_file)
    except (OSError, json.JSONDecodeError):
        return default_data

    if not isinstance(parsed_content, dict):
        return default_data

    return parsed_content


def read_trade_history(trading_log_path: Path, row_limit: int = 25) -> list[dict[str, str]]:
    """Read recent rows from trading_log.csv for display."""
    if not trading_log_path.exists():
        return []

    try:
        with trading_log_path.open(mode="r", encoding="utf-8", newline="") as csv_file:
            rows = list(csv.DictReader(csv_file))
    except (OSError, csv.Error):
        return []

    formatted_rows: list[dict[str, str]] = []
    for row in reversed(rows[-row_limit:]):
        formatted_rows.append({
            "timestamp": str(row.get("Timestamp", "")),
            "symbol": str(row.get("Symbol", "")),
            "side": str(row.get("Side", "")),
            "amount": str(row.get("Amount", "")),
            "price": str(row.get("Price", "")),
            "wallet": str(row.get("Wallet", "")),
            "note": str(row.get("Note", ""))
        })
    return formatted_rows


def create_flask_application() -> Flask:
    """Create and configure the Flask web dashboard application."""
    paths = resolve_dashboard_paths()
    application = Flask(
        __name__,
        template_folder=str(paths["templates_folder"])
    )

    @application.route("/")
    def index_page() -> str:
        """Render the HTML simulation dashboard."""
        default_snapshot: dict[str, Any] = {
            "updated_at": "Waiting for simulation loop...",
            "wallet_cash": 20.00,
            "realized_profit_loss": 0.00,
            "unrealized_profit_loss": 0.00,
            "base_currency": "USDT",
            "check_interval_seconds": 30,
            "positions": [],
            "recent_trades": []
        }
        snapshot = read_json_object(paths["status_snapshot_file"], default_snapshot)
        configuration = read_json_object(paths["configuration_file"], {})
        trade_history = read_trade_history(paths["trading_log_file"], row_limit=25)

        return render_template(
            "dashboard.html",
            snapshot=snapshot,
            configuration=configuration,
            trade_history=trade_history
        )

    @application.route("/api/simulation-status")
    def api_simulation_status() -> Response:
        """Return simulation status and trade log data as JSON."""
        snapshot = read_json_object(paths["status_snapshot_file"], {})
        trade_history = read_trade_history(paths["trading_log_file"], row_limit=25)
        return jsonify({
            "snapshot": snapshot,
            "trade_history": trade_history
        })

    return application


def main() -> None:
    """Start the Flask dashboard on port 5050."""
    dashboard_application = create_flask_application()
    dashboard_application.run(
        host="0.0.0.0",
        port=5050,
        debug=False
    )


if __name__ == "__main__":
    main()
