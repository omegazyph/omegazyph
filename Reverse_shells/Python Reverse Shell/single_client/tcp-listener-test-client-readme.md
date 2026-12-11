# TCP Listener & Test Client (`server.py` & `client.py`)

## Overview

This pair of Python 3 socket scripts provides a TCP listener (`server.py`) styled in the **omegazyph** terminal suite aesthetic alongside a companion test client (`client.py`) for verifying network connectivity and message exchange between two machines or local terminals.

## Scripts Included

* **`server.py` (`TCPListenerServer`)**: Creates an IPv4 TCP socket with `SO_REUSEADDR`, binds with bounded retries, accepts client connections, logs incoming UTF-8 messages, and sends acknowledgments (`ACK: ...`) with safe `OSError` and socket cleanup handling.
* **`client.py` (`run_client`)**: Connects to a target `(server_ip, server_port)` TCP listener, sends user-entered UTF-8 messages, prints server replies, and exits cleanly on `quit`, connection close, or socket error.

## Features

* **Bounded Socket Binding**: Retries `bind()` a limited number of times (`max_retries=3` by default) with a delay instead of using recursive retries.
* **Safe Socket & I/O Handling**: Uses context managers (`with`) and `finally` blocks to close sockets reliably and catches `OSError` exceptions explicitly.
* **Omegazyph Terminal Styling**: `server.py` includes a framed header banner, 24-bit RGB ANSI colors, and typewriter-style status messages.
* **Zero External Dependencies**: Both scripts rely only on Python's standard library (`socket`, `sys`, `time`).

## How to Run

### 1. Start the Server

On the listening machine, run:

```bash
python3 server.py
```

By default, `TCPListenerServer` binds to `127.0.0.1` on port `9999`. To allow connections from another machine on your network, update `host_address` in `main()` to your reachable IP address (or `0.0.0.0` to listen on all interfaces) and ensure your firewall permits inbound traffic on port `9999`.

### 2. Run the Client

On the connecting machine (or a second terminal), run:

```bash
python3 client.py
```

Update `server_ip` and `server_port` in `main()` / `run_client()` to match the server's address and port, then type messages and press Enter. Enter `quit` to close the session cleanly.

## Project Structure

```text
Socket_Listener/
|-- server.py
|-- client.py
|-- README.md
```

## Credits

* Created by **omegazyph**.