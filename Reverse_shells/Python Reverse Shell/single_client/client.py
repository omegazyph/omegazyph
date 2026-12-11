########################################################################################
# Date: 2026-12-11
# Script Name: client.py
# Author: omegazyph
# Updated: 2026-12-11
# Description:
#   Minimal Python 3 TCP client for testing connectivity and message exchange
#   against TCPListenerServer with explicit error handling and socket cleanup.
########################################################################################

import socket


def run_client(server_ip: str = "127.0.0.1", server_port: int = 9999) -> None:
    """Connect to the TCP server, send messages, and print server replies."""
    # Open an IPv4 TCP socket using a context manager so it closes automatically.
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
            client_socket.settimeout(10.0)
            client_socket.connect((server_ip, server_port))
            print(f"[+] Connected to {server_ip}:{server_port}")

            while True:
                message: str = input("Send message (or 'quit' to exit): ").strip()
                if not message:
                    continue

                # Encode the text string into bytes before sending over the TCP stream.
                client_socket.sendall(message.encode("utf-8"))
                reply: bytes = client_socket.recv(1024)
                if not reply:
                    print("[*] Server closed the connection.")
                    break

                print(f"[>] Server reply: {reply.decode('utf-8', errors='replace').strip()}")

                if message.lower() == "quit":
                    break
    except OSError as connection_error:
        print(f"[!] Connection error: {connection_error}")


if __name__ == "__main__":
    run_client()
