# Email Bomber v3.0

A terminal-based Python SMTP email utility authored by **omegazyph**, styled with custom ASCII branding, typewriter terminal output, read-only configuration presets, adjustable send intervals, and safe SMTP connection teardown.

## Project Structure

```text
email_bomber_suite/
|-- Email_Bomber_V3.0.py
|-- README.md
```

## Features

* **Terminal-First Workflow:** Interactive prompts for target address, send mode, delay interval, SMTP server/port, sender credentials, subject, and message body.
* **Provider Presets & Custom SMTP Support:** Quick selection for Gmail (`smtp.gmail.com`), Yahoo (`smtp.mail.yahoo.com`), and Outlook (`smtp-mail.outlook.com`) with port `587` as the default, or manual entry for custom SMTP hosts and ports.
* **Send Modes & Custom Counts:** Choose preset counts (`1000`, `500`, `250`) or select mode `4` to enter a positive custom message count.
* **Configurable Send Delay:** Set a custom pause in seconds between messages (or press `Enter` to use the `1.0` second default) to control pacing and reduce burst rate pressure.
* **Safe Connection Cleanup:** Uses `try` / `finally` blocks so the SMTP connection attempts a clean `.quit()` even if an error interrupts delivery.
* **Standard Library Only:** Built with `smtplib`, `sys`, `time`, and `types.MappingProxyType`—no external packages required.

## Requirements

* Python 3.8+ (uses `types.MappingProxyType` and standard library modules)
* Outbound network access to your target SMTP server and port (typically `587` with `STARTTLS`)
* Valid sender credentials (many providers require an App Password when two-factor authentication is enabled)

## Usage

Run the script from your terminal or Visual Studio Code integrated terminal:

```bash
python Email_Bomber_V3.0.py
```

Follow the prompts in order:

1. **Target email:** Destination address to receive the messages.
2. **Mode:** `1` (`1000`), `2` (`500`), `3` (`250`), or `4` (`Custom` amount).
3. **Delay between emails:** Number of seconds to wait between sends (defaults to `1.0` if left blank).
4. **Server & SMTP port:** Choose `1`, `2`, or `3` (press `Enter` for port `587`), or enter a custom SMTP hostname and port number.
5. **Sender email & password:** Authenticating account address and password/app password.
6. **Subject & message:** Email subject line and message body.

## Architecture Overview

* `Imports`: Centralizes standard library imports (`smtplib`, `sys`, `time`, `MappingProxyType`).
* `Color_Codes`: Holds bold and 24-bit ANSI escape sequences for terminal output.
* `logo`: Stores the `OMEGAZYPH` logo and raw-string `EMAIL_BOMBER_BANNER` art (`r"""..."""` to avoid invalid escape sequence warnings).
* `fuctions`: Provides read-only `SERVER_PRESETS` and `MODE_PRESETS` mappings, typewriter output (`print_color`), centered ASCII banners (`print_ascii_banner`), and categorized status messages (`print_message`).
* `User_Input`: Handles interactive terminal input and validation for non-empty fields, message counts, send delays, and SMTP hosts/ports.
* `Mail_Sender`: Opens the TLS SMTP session, sends messages with configurable delays, and closes the connection cleanly in a `finally` block.
* `Main_Process`: Orchestrates startup branding, input collection, delivery execution, and error reporting.
