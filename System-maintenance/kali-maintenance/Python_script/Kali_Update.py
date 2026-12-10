#!/usr/bin/env python

# ==============================================================================
# Date:         2026-01-13
# Script Name:  Kali_Update.py
# Author:       omegazyph
# Updated:      2026-12-10
# Description:  Python-based update manager for Kali Linux Live with
#               persistence. Checks disk space, clears stale dpkg locks,
#               verifies graphical packages, runs system upgrades and cleanup,
#               streams live output with timers, and uses omegazyph styling.
# ==============================================================================


class Imports:
    """Container for standard library imports."""

    # Import os for checking root privileges and filesystem paths
    import os

    # Import shutil for checking available disk space
    import shutil

    # Import subprocess for running system commands with live output streaming
    import subprocess

    # Import sys for clean terminal exit handling and stdout flushing
    import sys

    # Import time for character delays and command execution timers
    import time


class Color_Codes:
    """Define bold and 24-bit ANSI escape sequences for colored terminal output."""

    BLUE = "\033[1;34m"
    BOLD = "\033[1m"
    CYAN = "\033[1;36m"
    GREEN = "\033[1;32m"
    MAGENTA = "\033[38;2;255;0;144m"
    PURPLE = "\033[1;35m"
    RED = "\033[1;31m"
    RESET = "\033[0m"
    YELLOW = "\033[1;33m"


class Banners:
    """Container for startup logos and section banners."""

    # Store the custom ASCII logo for terminal display
    OMEGAZYPH_LOGO = r"""
       ___  __  __ _____ ____    _   ______     ______  _   _
      / _ \|  \/  | ____/ ___|  / \  |__  /\ \ / /  _ \| | | |
     | | | | |\/| |  _|| |  _  / _ \   / /  \ V /| |_) | |_| |
     | |_| | |  | | |__| |_| |/ ___ \ / /_   | | |  __/|  _  |
      \___/|_|  |_|_____\____/_/   \_/____|  |_| |_|   |_| |_|
                            OMEGAZYPH
    """

    # Store the Kali Updater ASCII title banner
    UPDATER_TITLE = r"""
    ====================================================================
     _  __    _    _     ___   _   _ ____  ____    _  _____ _____ ____
    | |/ /   / \  | |   |_ _| | | | |  _ \|  _ \  / \|_   _| ____|  _ \
    | ' /   / _ \ | |    | |  | | | | |_) | | | |/ _ \ | | |  _| | |_) |
    | . \  / ___ \| |___ | |  | |_| |  __/| |_| / ___ \| | | |___|  _ <
    |_|\_\/_/   \_\_____|___|  \___/|_|   |____/_/   \_\_| |_____|_| \_\
    ====================================================================
    """

    @staticmethod
    def print_logo(logo_text=OMEGAZYPH_LOGO, color=Color_Codes.PURPLE):
        """Print the startup logo line by line using colored typing output."""
        for line in logo_text.splitlines():
            if line:
                Terminal_UI.print_color(f"{Color_Codes.BOLD}{color}{line}{Color_Codes.RESET}")

    @staticmethod
    def print_title_banner():
        """Print the Kali Updater ASCII title banner."""
        for line in Banners.UPDATER_TITLE.splitlines():
            if line:
                Terminal_UI.print_color(f"{Color_Codes.BOLD}{Color_Codes.GREEN}{line}{Color_Codes.RESET}")


class Terminal_UI:
    """Container for terminal output, banners, and status messages."""

    @staticmethod
    def print_color(text, color=Color_Codes.CYAN):
        """Print text one character at a time with a short delay for a typing effect."""
        Imports.sys.stdout.write(color)
        for character in text:
            Imports.sys.stdout.write(character)
            Imports.sys.stdout.flush()
            Imports.time.sleep(0.005)
        print(Color_Codes.RESET)

    @staticmethod
    def print_section_banner(banner_title="Kali Updater"):
        """Print a dynamically centered section banner."""
        total_width = 65
        title_length = len(banner_title)
        padding = max(0, (total_width - title_length) // 2)
        leading_spaces = " " * padding
        border_line = "=" * total_width

        Terminal_UI.print_color(f"{Color_Codes.PURPLE}{border_line}{Color_Codes.RESET}")
        Terminal_UI.print_color(
            f"{Color_Codes.BOLD}{Color_Codes.BLUE}{leading_spaces}{banner_title}{Color_Codes.RESET}"
        )
        Terminal_UI.print_color(f"{Color_Codes.PURPLE}{border_line}{Color_Codes.RESET}")

    @staticmethod
    def print_message(message_type, message_text=""):
        """Print a prefixed, color-coded status message."""
        if message_type == "error":
            Terminal_UI.print_color(f"{Color_Codes.BOLD}{Color_Codes.RED}[X] {message_text}{Color_Codes.RESET}")
        elif message_type == "info":
            Terminal_UI.print_color(f"{Color_Codes.BOLD}{Color_Codes.BLUE}[*] {message_text}{Color_Codes.RESET}")
        elif message_type == "status":
            Terminal_UI.print_color(f"{Color_Codes.BOLD}{Color_Codes.MAGENTA}[~] {message_text}{Color_Codes.RESET}")
        elif message_type == "success":
            Terminal_UI.print_color(f"{Color_Codes.BOLD}{Color_Codes.GREEN}[+] {message_text}{Color_Codes.RESET}")
        elif message_type == "warning":
            Terminal_UI.print_color(f"{Color_Codes.BOLD}{Color_Codes.YELLOW}[!] {message_text}{Color_Codes.RESET}")
        else:
            print(message_text)


class Kali_Updater:
    """Manages environment checks, live command execution, and persistent Kali updates."""

    DPKG_FRONTEND_LOCK = "/var/lib/dpkg/lock-frontend"
    MINIMUM_FREE_GIGABYTES = 3

    def __init__(self):
        # Ensure non-interactive prompts do not stall during package upgrades
        self.command_environment = Imports.os.environ.copy()
        self.command_environment["DEBIAN_FRONTEND"] = "noninteractive"

    def run_command(self, command_arguments):
        """
        Execute a command argument list while streaming live output and timing execution.

        Args:
            command_arguments (list[str]): Command and arguments to execute.

        Returns:
            bool: True if the command exited with status code 0, otherwise False.
        """
        formatted_command = " ".join(command_arguments)
        Terminal_UI.print_message("status", f"Running: {formatted_command}")
        start_timestamp = Imports.time.time()

        try:
            process_handle = Imports.subprocess.Popen(
                command_arguments,
                shell=False,
                stdout=Imports.subprocess.PIPE,
                stderr=Imports.subprocess.STDOUT,
                text=True,
                bufsize=1,
                env=self.command_environment
            )

            if process_handle.stdout is not None:
                for output_line in process_handle.stdout:
                    print(f"  > {output_line}", end="")
                    Imports.sys.stdout.flush()

            return_code = process_handle.wait()
            elapsed_seconds = Imports.time.time() - start_timestamp

            if return_code == 0:
                Terminal_UI.print_message(
                    "success",
                    f"Completed in {elapsed_seconds:.2f} seconds."
                )
                return True

            Terminal_UI.print_message(
                "error",
                f"Command failed with exit code {return_code} after {elapsed_seconds:.2f} seconds."
            )
            return False

        except (OSError, Imports.subprocess.SubprocessError) as command_error:
            Terminal_UI.print_message("error", f"Execution error: {command_error}")
            return False

    def check_environment(self):
        """Verify available disk space and clear stale dpkg frontend locks if present."""
        Terminal_UI.print_section_banner("Environment Check")

        try:
            _, _, free_bytes = Imports.shutil.disk_usage("/")
            free_gigabytes = free_bytes // (1024 ** 3)
            if free_gigabytes < self.MINIMUM_FREE_GIGABYTES:
                Terminal_UI.print_message(
                    "warning",
                    f"Low disk space on '/': {free_gigabytes} GB available "
                    f"(recommended at least {self.MINIMUM_FREE_GIGABYTES} GB)."
                )
            else:
                Terminal_UI.print_message("success", f"Available space on '/': {free_gigabytes} GB")
        except OSError as disk_error:
            Terminal_UI.print_message("warning", f"Could not check disk space: {disk_error}")

        if Imports.os.path.exists(self.DPKG_FRONTEND_LOCK):
            Terminal_UI.print_message("warning", "Found stale dpkg frontend lock. Attempting cleanup...")
            try:
                Imports.os.remove(self.DPKG_FRONTEND_LOCK)
                Terminal_UI.print_message("success", "Removed stale dpkg frontend lock file.")
            except OSError as lock_error:
                Terminal_UI.print_message("error", f"Could not remove lock file: {lock_error}")
            self.run_command(["dpkg", "--configure", "-a"])

    def perform_update(self):
        """Execute package index refresh, graphical packages, upgrade, and cache cleanup."""
        Terminal_UI.print_section_banner("System Update Workflow")

        Terminal_UI.print_message("info", "[1/4] Updating package lists...")
        self.run_command(["apt-get", "update"])

        Terminal_UI.print_message("info", "[2/4] Verifying graphical dependencies (xinit, xorg, xfce)...")
        self.run_command(["apt-get", "install", "-y", "xinit", "xorg", "kali-desktop-xfce"])

        Terminal_UI.print_message("info", "[3/4] Performing full distribution upgrade...")
        self.run_command(["apt-get", "dist-upgrade", "-y"])

        Terminal_UI.print_message("info", "[4/4] Cleaning up unused packages and package cache...")
        self.run_command(["apt-get", "autoremove", "-y"])
        self.run_command(["apt-get", "autoclean"])

        Terminal_UI.print_message("success", "Kali Linux persistent update cycle complete!")

    def start(self):
        """Run the full Kali Updater workflow."""
        Banners.print_logo()
        Banners.print_title_banner()

        if Imports.os.geteuid() != 0:
            Terminal_UI.print_message(
                "warning",
                "Root privileges are required. Run this script with: sudo python3 Kali_Update.py"
            )
            return

        self.check_environment()
        self.perform_update()


if __name__ == "__main__":
    try:
        updater_session = Kali_Updater()
        updater_session.start()
    except KeyboardInterrupt:
        print()
        Terminal_UI.print_message("warning", "Update interrupted by user. Exiting cleanly.")
    finally:
        Imports.sys.exit(0)
