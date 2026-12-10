#!/usr/bin/env python

# ==============================================================================
# Project Structure:
#   email_bomber_suite/
#   |-- Email_Bomber_V3.0.py
#
# Date:         2026-12-10
# Script Name:  Email_Bomber_V3.0.py
# Author:       omegazyph
# Updated:      2026-12-10
# Description:  Terminal-based SMTP email sender with omegazyph styling,
#               preset provider selection, custom count support, configurable
#               send delay, and safe connection cleanup.
# ==============================================================================


class Imports:
    """Container for standard library imports."""

    # Import smtplib to handle SMTP connections, TLS encryption, and sending mail
    import smtplib

    # Import sys for clean application exit handling
    import sys

    # Import time for character delays and configurable pauses between emails
    import time

    # Import MappingProxyType to expose read-only preset mappings
    from types import MappingProxyType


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


class logo:
    """Container for startup ASCII branding and display helpers."""

    # Store the custom ASCII logo for terminal display
    OMEGAZYPH_LOGO = r"""
       ___  __  __ _____ ____    _   ______     ______  _   _
      / _ \|  \/  | ____/ ___|  / \  |__  /\ \ / /  _ \| | | |
     | | | | |\/| |  _|| |  _  / _ \   / /  \ V /| |_) | |_| |
     | |_| | |  | | |__| |_| |/ ___ \ / /_   | | |  __/|  _  |
      \___/|_|  |_|_____\____/_/   \_/____|  |_| |_|   |_| |_|
                            OMEGAZYPH
    """

    # Store the Email Bomber version 3.0 ASCII banner art as a raw string
    EMAIL_BOMBER_BANNER = r"""
             . . .                   #########################################################
              \|/                    # _____           ____                  _               #
            `--+--'                  #| ____|_ __ ___ | __ )  ___  _ __ ___ | |__   ___ _ __ #
              /|\                    #|  _| | '_ ` _ \|  _ \ / _ \| '_ ` _ \| '_ \ / _ \ '__|#
             ' | '                   #| |___| | | | | | |_) | (_) | | | | | | |_) |  __/ |   #
               |                     #|_____|_| |_| |_|____/ \___/|_| |_| |_|_.__/ \___|_|   #
               |                     #########################################################
           ,--'#`--.                                                        Version: 3.0
           |#######|                                                        Author: Omegazyph
        _.-'#######`-._
     ,-'###############`-.
   ,'#####################`,
  /#########################\
 |###########################|
|#############################|
|#############################|
|#############################|
|#############################|
 |###########################|
  \#########################/
   `.#####################,'
     `._###############_,'
        `--..#####..--'
_______________________________________________________________________________________________________________
"""

    @staticmethod
    def print_logo(logo_text=OMEGAZYPH_LOGO, color=Color_Codes.PURPLE):
        """Print the startup logo using the typing effect and color formatting."""
        # Print each non-empty line so multi-line ASCII art renders cleanly
        for line in logo_text.splitlines():
            if line:
                fuctions.print_color(f"{Color_Codes.BOLD}{color}{line}{Color_Codes.RESET}")


class fuctions:
    """Container for terminal output, banner, and status message helpers."""

    # Read-only provider presets mapping selection numbers to SMTP hosts
    SERVER_PRESETS = Imports.MappingProxyType({
        "1": "smtp.gmail.com",
        "2": "smtp.mail.yahoo.com",
        "3": "smtp-mail.outlook.com"
    })

    # Read-only mode presets mapping selection numbers to message counts
    MODE_PRESETS = Imports.MappingProxyType({
        "1": 1000,
        "2": 500,
        "3": 250
    })

    @staticmethod
    def print_color(text, color=Color_Codes.CYAN):
        """Print text one character at a time with a short delay for a typing effect."""
        # Apply the selected ANSI color before writing characters
        Imports.sys.stdout.write(color)
        # Write each character and flush standard output immediately so delays appear live
        for character in text:
            Imports.sys.stdout.write(character)
            Imports.sys.stdout.flush()
            Imports.time.sleep(0.01)
        # Reset terminal formatting and end the line
        print(Color_Codes.RESET)

    @staticmethod
    def print_ascii_banner(banner_title="Default Title Starting"):
        """Print a dynamically centered starting or section ASCII banner."""
        # Set the total character width for the banner border
        total_width = 65
        # Calculate leading spaces needed to center the title inside the banner width
        title_length = len(banner_title)
        padding = (total_width - title_length) // 2

        # Generate the exact amount of leading spaces for centering
        leading_spaces = " " * padding

        # Build the horizontal border line
        separator_line = "=" * total_width

        # Print the top border, centered title, and bottom border using the typing effect
        fuctions.print_color(f"{Color_Codes.PURPLE}{separator_line}{Color_Codes.RESET}")
        fuctions.print_color(f"{Color_Codes.BOLD}{Color_Codes.BLUE}{leading_spaces}{banner_title}{Color_Codes.RESET}")
        fuctions.print_color(f"{Color_Codes.PURPLE}{separator_line}{Color_Codes.RESET}")

    @staticmethod
    def print_message(message_type, message_text=""):
        """Unified message printing method using ANSI color formatting."""
        # Choose the prefix marker and ANSI color based on the message category
        if message_type == "error":
            fuctions.print_color(f"{Color_Codes.BOLD}{Color_Codes.RED}[X] {message_text}{Color_Codes.RESET}")
        elif message_type == "info":
            fuctions.print_color(f"{Color_Codes.BOLD}{Color_Codes.BLUE}[*] {message_text}{Color_Codes.RESET}")
        elif message_type == "status":
            fuctions.print_color(f"{Color_Codes.BOLD}{Color_Codes.MAGENTA}[~] {message_text}{Color_Codes.RESET}")
        elif message_type == "success":
            fuctions.print_color(f"{Color_Codes.BOLD}{Color_Codes.GREEN}[+] {message_text}{Color_Codes.RESET}")
        elif message_type == "warning":
            fuctions.print_color(f"{Color_Codes.BOLD}{Color_Codes.YELLOW}[!] {message_text}{Color_Codes.RESET}")
        else:
            # Print plain text when the message type does not match a known category
            print(message_text)


class User_Input:
    """Container for interactive terminal prompts and validation."""

    @staticmethod
    def prompt_non_empty(prompt_label):
        """
        Prompt the user until a non-empty text string is entered.

        Args:
            prompt_label (str): Label shown to the user.

        Returns:
            str: Trimmed non-empty string.
        """
        while True:
            user_value = input(
                f"{Color_Codes.BOLD}{Color_Codes.CYAN}{prompt_label}: {Color_Codes.RESET}"
            ).strip()
            if user_value:
                return user_value
            fuctions.print_message("warning", "Input cannot be empty. Please try again.")

    @staticmethod
    def prompt_message_count():
        """
        Prompt for a mode (1-4) and return the target message count.

        Returns:
            int: Positive number of messages to send.
        """
        while True:
            mode_choice = input(
                f"{Color_Codes.BOLD}{Color_Codes.CYAN}"
                "Enter mode (1: 1000, 2: 500, 3: 250, 4: Custom): "
                f"{Color_Codes.RESET}"
            ).strip()

            if mode_choice in fuctions.MODE_PRESETS:
                return fuctions.MODE_PRESETS[mode_choice]

            if mode_choice == "4":
                custom_raw = input(
                    f"{Color_Codes.BOLD}{Color_Codes.CYAN}Enter custom amount: {Color_Codes.RESET}"
                ).strip()
                try:
                    custom_amount = int(custom_raw)
                    if custom_amount > 0:
                        return custom_amount
                    fuctions.print_message("warning", "Custom amount must be greater than zero.")
                except ValueError:
                    fuctions.print_message("warning", "Please enter a valid whole number for custom amount.")
                continue

            fuctions.print_message("warning", "Invalid mode. Choose 1, 2, 3, or 4.")

    @staticmethod
    def prompt_send_delay(default_delay=1.0):
        """
        Prompt for a pause in seconds between emails, defaulting if left blank.

        Args:
            default_delay (float): Default pause duration in seconds.

        Returns:
            float: Non-negative delay in seconds.
        """
        while True:
            delay_raw = input(
                f"{Color_Codes.BOLD}{Color_Codes.CYAN}"
                f"Enter delay between emails in seconds [press Enter for {default_delay}]: "
                f"{Color_Codes.RESET}"
            ).strip()

            if not delay_raw:
                return float(default_delay)

            try:
                delay_seconds = float(delay_raw)
                if delay_seconds >= 0.0:
                    return delay_seconds
                fuctions.print_message("warning", "Delay cannot be negative.")
            except ValueError:
                fuctions.print_message("warning", "Please enter a valid number for delay seconds.")

    @staticmethod
    def prompt_server_and_port():
        """
        Prompt for an SMTP server preset (1-3) or custom host and port number.

        Returns:
            tuple[str, int]: Resolved SMTP host and port integer.
        """
        while True:
            server_choice = input(
                f"{Color_Codes.BOLD}{Color_Codes.CYAN}"
                "Enter server (1: Gmail, 2: Yahoo, 3: Outlook, or custom host): "
                f"{Color_Codes.RESET}"
            ).strip()

            if not server_choice:
                fuctions.print_message("warning", "Server cannot be empty.")
                continue

            if server_choice in fuctions.SERVER_PRESETS:
                resolved_host = fuctions.SERVER_PRESETS[server_choice]
                default_port = 587
            else:
                resolved_host = server_choice
                default_port = None

            port_prompt_text = (
                f"Enter SMTP port [press Enter for {default_port}]"
                if default_port is not None
                else "Enter SMTP port number"
            )
            port_raw = input(
                f"{Color_Codes.BOLD}{Color_Codes.CYAN}{port_prompt_text}: {Color_Codes.RESET}"
            ).strip()

            if not port_raw and default_port is not None:
                return resolved_host, default_port

            try:
                port_number = int(port_raw)
                if port_number > 0:
                    return resolved_host, port_number
                fuctions.print_message("warning", "Port number must be greater than zero.")
            except ValueError:
                fuctions.print_message("warning", "Please enter a valid numeric port.")


class Mail_Sender:
    """Container for SMTP connection setup and message delivery logic."""

    @staticmethod
    def deliver_messages(
        server_host,
        smtp_port,
        sender_email,
        sender_password,
        target_email,
        subject_text,
        body_text,
        message_count,
        delay_seconds=1.0
    ):
        """
        Connect via TLS to the SMTP server and send the requested message count.

        Args:
            server_host (str): SMTP server address.
            smtp_port (int): SMTP port number.
            sender_email (str): Sender email address.
            sender_password (str): Sender account or app password.
            target_email (str): Destination email address.
            subject_text (str): Email subject line.
            body_text (str): Email message body.
            message_count (int): Number of messages to send.
            delay_seconds (float): Pause duration between sent messages.

        Returns:
            int: Total number of messages sent successfully.
        """
        formatted_message = (
            f"From: {sender_email}\n"
            f"To: {target_email}\n"
            f"Subject: {subject_text}\n\n"
            f"{body_text}\n"
        )

        smtp_connection = None
        sent_count = 0

        try:
            fuctions.print_message("status", f"Connecting to {server_host}:{smtp_port}...")
            smtp_connection = Imports.smtplib.SMTP(server_host, smtp_port, timeout=15)
            smtp_connection.ehlo()
            smtp_connection.starttls()
            smtp_connection.ehlo()
            smtp_connection.login(sender_email, sender_password)
            fuctions.print_message("success", "Authenticated with SMTP server.")

            for send_index in range(message_count):
                smtp_connection.sendmail(sender_email, target_email, formatted_message)
                sent_count += 1
                fuctions.print_message("info", f"Sent email #{sent_count} to {target_email}")

                # Pause between sends, skipping the sleep after the final email
                if delay_seconds > 0.0 and send_index < (message_count - 1):
                    Imports.time.sleep(delay_seconds)

        finally:
            # Close the SMTP connection cleanly even if an error occurs mid-run
            if smtp_connection is not None:
                try:
                    smtp_connection.quit()
                    fuctions.print_message("status", "Closed SMTP connection.")
                except Imports.smtplib.SMTPException as close_error:
                    fuctions.print_message("warning", f"Could not close SMTP cleanly: {close_error}")

        return sent_count


class Main_Process:
    """Main execution container for the terminal Email Bomber v3.0."""

    @staticmethod
    def run():
        """Run the interactive terminal workflow."""
        logo.print_logo()
        fuctions.print_ascii_banner("Email Bomber v3.0")
        print(f"{Color_Codes.BOLD}{Color_Codes.GREEN}{logo.EMAIL_BOMBER_BANNER}{Color_Codes.RESET}")

        target_email = User_Input.prompt_non_empty("Enter target email")
        message_count = User_Input.prompt_message_count()
        delay_seconds = User_Input.prompt_send_delay(default_delay=1.0)
        server_host, smtp_port = User_Input.prompt_server_and_port()
        sender_email = User_Input.prompt_non_empty("Enter sender email")
        sender_password = User_Input.prompt_non_empty("Enter sender password")
        subject_text = input(
            f"{Color_Codes.BOLD}{Color_Codes.CYAN}Enter subject: {Color_Codes.RESET}"
        ).strip()
        body_text = input(
            f"{Color_Codes.BOLD}{Color_Codes.CYAN}Enter message: {Color_Codes.RESET}"
        )

        fuctions.print_message(
            "info",
            f"Target: {target_email} | Count: {message_count} | Delay: {delay_seconds}s"
        )

        try:
            sent_total = Mail_Sender.deliver_messages(
                server_host=server_host,
                smtp_port=smtp_port,
                sender_email=sender_email,
                sender_password=sender_password,
                target_email=target_email,
                subject_text=subject_text,
                body_text=body_text,
                message_count=message_count,
                delay_seconds=delay_seconds
            )
            fuctions.print_message("success", f"Completed. Sent {sent_total} email(s).")
        except Imports.smtplib.SMTPException as smtp_error:
            fuctions.print_message("error", f"SMTP error: {smtp_error}")
        except OSError as os_error:
            fuctions.print_message("error", f"Connection error: {os_error}")

        fuctions.print_ascii_banner("Email Bomber Complete")


if __name__ == "__main__":
    Main_Process.run()
    Imports.sys.exit(0)
