# Omegazyph Live Crypto Trading Bot

**Author:** omegazyph\
**Directory:** `Crypto_bots/Live_versions/Live_Version`\
**Description:** Automated live cryptocurrency trading bot featuring continuous market execution (`main_bot_loop.py`), local configuration parameters (`config.json`, `.env`), structured CSV trade and error logging, and realized Profit & Loss (PnL) reporting (`check_realized_pnl.py`).

---

## Project Structure

```text
Live_Version/
├── .env_example                # Template for API keys and environment secrets
├── config.json                 # Local runtime settings (ignored by .gitignore; create locally)
├── live_trade_log.csv          # Recorded live trade executions and fill data
├── error_log.csv               # Runtime exceptions, API errors, and warning logs
└── scripts/
    ├── main_bot_loop.py        # Primary execution loop for live market monitoring & orders
    └── check_realized_pnl.py   # Utility script to calculate and audit realized PnL
```

---

## Prerequisites & Setup

1. **Python Version:** Python 3.10 or higher is recommended.
2. **Environment Variables:** Copy `.env_example` to `.env` in the `Live_Version` root directory and populate your exchange API credentials:

   ```bash
   cp .env_example .env
   ```

3. **Local Configuration (`config.json`):** `config.json` is intentionally excluded in `.gitignore` and is not included in the repository. Create `config.json` in the `Live_Version` root folder with your trading pairs, position sizing, polling intervals, and risk limits before launching live execution.

---

## Usage

### 1. Start the Live Trading Bot

Run the main execution loop from the `Live_Version` root folder:

```bash
python scripts/main_bot_loop.py
```

### 2. Check Realized PnL

Run the PnL utility script at any time to calculate realized gains and losses from `live_trade_log.csv`:

```bash
python scripts/check_realized_pnl.py
```

---

## Logs & Monitoring

* **`live_trade_log.csv`:** Appends executed orders, timestamps, trade sides, prices, and quantities for auditing and PnL calculation.
* **`error_log.csv`:** Captures connection drops, rate limits, and execution errors without silently failing.

---

## Operational Notes

* **Security & `.gitignore`:** Neither `.env` nor `config.json` is tracked in Git. Never commit active API secrets or local runtime configs to version control, and ensure exchange API keys have trading permissions enabled with withdrawal permissions disabled.
* **Configuration Updates:** Changes to `config.json` or `.env` require stopping and restarting `scripts/main_bot_loop.py` to take effect.
* **Log Inspection:** Both `live_trade_log.csv` and `error_log.csv` can be inspected or read by `check_realized_pnl.py` while the bot is running, though manual edits to the CSVs should only be performed when the loop is stopped.
  