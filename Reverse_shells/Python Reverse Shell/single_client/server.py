########################################################################################
# Date: 2026-12-11
# Script Name: server.py
# Author: omegazyph
# Updated: 2026-12-11
# Description:
#   A cleaned-up Python 3 TCP socket listener styled in the omegazyph terminal
#   suite aesthetic, featuring structured class design, controlled bind retries,
#   explicit exception handling, safe socket resource cleanup, and inline comments.
########################################################################################

# Import standard library modules for TCP networking, terminal output, and timing.
import socket
import sys
import time


class TCPListenerServer:
    """Manage a TCP socket listener with controlled binding and clean shutdown."""

    def __init__(self, host_address: str = "127.0.0.1", listen_port: int = 9999) -> None:
        """Initialize connection settings, socket state, and omegazyph CLI colors."""
        # Bind to loopback by default so local lab testing stays isolated unless specified.
        self.host_address: str = host_address
        self.listen_port: int = listen_port
        self.server_socket: socket.socket | None = None

        # Define ANSI 24-bit RGB color sequences and text formatting codes.
        self.magenta: str = "\033[38;2;255;0;144m"
        self.cyan: str = "\033[38;2;0;255;255m"
        self.green: str = "\033[38;2;57;255;20m"
        self.yellow: str = "\033[38;2;255;215;0m"
        self.red: str = "\033[38;2;255;49;49m"
        self.white: str = "\033[38;2;240;240;240m"
        self.bold: str = "\033[1m"
        self.reset: str = "\033[0m"
        self.terminal_width: int = 76

    def typewriter_print(self, message: str, color: str = "", delay: float = 0.012) -> None:
        """Print a message character-by-character with ANSI color support."""
        # Write the color code first, then flush each character as it appears.
        sys.stdout.write(color)
        for character in message:
            sys.stdout.write(character)
            sys.stdout.flush()
            time.sleep(delay)
        sys.stdout.write(f"{self.reset}\n")
        sys.stdout.flush()

    def display_banner(self) -> None:
        """Render the omegazyph header frame for the TCP listener."""
        top_border: str = "╔" + ("═" * (self.terminal_width - 2)) + "╗"
        bottom_border: str = "╚" + ("═" * (self.terminal_width - 2)) + "╝"
        title_line: str = "OMEGAZYPH TCP SOCKET LISTENER".center(self.terminal_width - 2)
        subtitle_line: str = "[ STRUCTURED SOCKET & EXCEPTION HANDLING ]".center(
            self.terminal_width - 2
        )

        print(f"{self.magenta}{top_border}{self.reset}")
        print(f"{self.magenta}║{self.cyan}{self.bold}{title_line}{self.reset}{self.magenta}║{self.reset}")
        print(f"{self.magenta}║{self.yellow}{subtitle_line}{self.reset}{self.magenta}║{self.reset}")
        print(f"{self.magenta}{bottom_border}{self.reset}\n")

    def create_socket(self) -> bool:
        """Create a new IPv4 TCP socket instance."""
        try:
            # Create a standard IPv4 stream socket with address reuse enabled.
            new_socket: socket.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            new_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket = new_socket
            self.typewriter_print(
                "[*] TCP socket created successfully.",
                color=self.green,
                delay=0.01,
            )
            return True
        except OSError as socket_error:
            self.typewriter_print(
                f"[!] Socket creation error: {socket_error}",
                color=self.red,
                delay=0.01,
            )
            return False

    def bind_socket(self, max_retries: int = 3, retry_delay: float = 1.0) -> bool:
        """Bind the TCP socket to the configured host and port with bounded retries."""
        if self.server_socket is None:
            self.typewriter_print(
                "[!] Cannot bind before creating a socket.",
                color=self.red,
                delay=0.01,
            )
            return False

        # Retry a limited number of times instead of recursing infinitely.
        for attempt_number in range(1, max_retries + 1):
            try:
                self.typewriter_print(
                    f"[*] Binding to {self.host_address}:{self.listen_port} "
                    f"(attempt {attempt_number}/{max_retries})...",
                    color=self.cyan,
                    delay=0.01,
                )
                self.server_socket.bind((self.host_address, self.listen_port))
                self.server_socket.listen(5)
                self.typewriter_print(
                    f"[+] Listening on {self.host_address}:{self.listen_port} (backlog: 5).",
                    color=self.green,
                    delay=0.01,
                )
                return True
            except OSError as bind_error:
                self.typewriter_print(
                    f"[!] Bind error on attempt {attempt_number}: {bind_error}",
                    color=self.red,
                    delay=0.01,
                )
                if attempt_number < max_retries:
                    time.sleep(retry_delay)

        self.typewriter_print(
            "[!] Exhausted socket bind retries.",
            color=self.red,
            delay=0.01,
        )
        return False

    def handle_client(self, client_connection: socket.socket, client_address: tuple[str, int]) -> None:
        """Exchange basic status or echo messages with a connected client."""
        client_ip: str = client_address[0]
        client_port: int = client_address[1]
        print(
            f"\n{self.green}[+] Connection established{self.reset} | "
            f"{self.white}IP: {client_ip} | Port: {client_port}{self.reset}"
        )

        # Use a context manager so the client socket always closes cleanly.
        with client_connection:
            while True:
                try:
                    raw_message: bytes = client_connection.recv(1024)
                    if not raw_message:
                        self.typewriter_print(
                            f"[*] Client {client_ip}:{client_port} disconnected.",
                            color=self.yellow,
                            delay=0.01,
                        )
                        break

                    decoded_message: str = raw_message.decode("utf-8", errors="replace").strip()
                    print(f"{self.cyan}[<] Received:{self.reset} {decoded_message}")

                    if decoded_message.lower() == "quit":
                        client_connection.sendall(b"Closing connection.\n")
                        break

                    acknowledgment: str = f"ACK: {decoded_message}\n"
                    client_connection.sendall(acknowledgment.encode("utf-8"))
                except OSError as transfer_error:
                    self.typewriter_print(
                        f"[!] Socket communication error: {transfer_error}",
                        color=self.red,
                        delay=0.01,
                    )
                    break

    def accept_connections(self) -> None:
        """Accept incoming TCP client connections until stopped."""
        if self.server_socket is None:
            return

        while True:
            try:
                client_connection, client_address = self.server_socket.accept()
                self.handle_client(client_connection, client_address)
            except OSError as accept_error:
                self.typewriter_print(
                    f"[!] Error accepting connection: {accept_error}",
                    color=self.red,
                    delay=0.01,
                )
                break

    def close_server_socket(self) -> None:
        """Close the listening server socket if it is open."""
        if self.server_socket is not None:
            try:
                self.server_socket.close()
                self.typewriter_print(
                    "[*] Server socket closed cleanly.",
                    color=self.magenta,
                    delay=0.01,
                )
            except OSError as close_error:
                self.typewriter_print(
                    f"[!] Error closing server socket: {close_error}",
                    color=self.red,
                    delay=0.01,
                )
            finally:
                self.server_socket = None

    def run(self) -> None:
        """Run the full TCP listener lifecycle with guaranteed cleanup."""
        self.display_banner()
        if not self.create_socket():
            return
        if not self.bind_socket():
            self.close_server_socket()
            return

        try:
            self.accept_connections()
        finally:
            self.close_server_socket()


def main() -> None:
    """Entry point for the cleaned TCP listener script."""
    listener = TCPListenerServer(host_address="127.0.0.1", listen_port=9999)
    try:
        listener.run()
    except KeyboardInterrupt:
        print("\n\033[38;2;255;49;49m[!] Interrupted by user. Shutting down cleanly.\033[0m")
        listener.close_server_socket()


if __name__ == "__main__":
    main()
