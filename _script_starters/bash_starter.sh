#!/usr/bin/env bash

# ==========================================================================================
# Date:         2026-09-13
# Script Name:  bash_starter.sh
# Author:       omegazyph
# Updated:      2026-11-30
# Description:  Core Bash starter script providing ANSI colors, startup ASCII logo,
#               typewriter terminal output, unified status messaging, and dynamically
#               centered banners matching python_starter.py.
# File Structure:
#   bash_starter_project/
#     └── src/
#         └── bash_starter.sh
# ==========================================================================================

# region --- Color_Codes ---
# Define bold ANSI escape sequences for colored terminal output
BLUE='\033[1;34m'
BOLD='\033[1m'
CYAN='\033[1;36m'
GREEN='\033[1;32m'
MAGENTA='\033[38;2;255;0;144m'
PURPLE='\033[1;35m'
RED='\033[1;31m'
RESET='\033[0m'
YELLOW='\033[1;33m'
# endregion

# region --- logo ---
# Store the custom ASCII logo so it can be printed cleanly at startup
OMEGAZYPH_LOGO='
       ___  __  __ _____ ____    _   ______     ______  _   _
      / _ \|  \/  | ____/ ___|  / \  |__  /\ \ / /  _ \| | | |
     | | | | |\/| |  _|| |  _  / _ \   / /  \ V /| |_) | |_| |
     | |_| | |  | | |__| |_| |/ ___ \ / /_   | | |  __/|  _  |
      \___/|_|  |_|_____\____/_/   \_/____|  |_| |_|   |_| |_|
                            OMEGAZYPH
'

# Print the startup logo using the typing effect and color formatting
logo_print_logo() {
    local logo_text="${1:-$OMEGAZYPH_LOGO}"
    local logo_color="${2:-$PURPLE}"
    local line=""

    # Read each line and print non-empty lines with bold color styling
    while IFS= read -r line; do
        if [[ -n "$line" ]]; then
            print_color "${line}" "${BOLD}${logo_color}"
        fi
    done <<< "$logo_text"
}
# endregion

# region --- fuctions ---
# Print text one character at a time with a short delay for a typing effect
print_color() {
    local text="$1"
    local color="${2:-$CYAN}"
    local typing_delay="${3:-0.002}"
    local index=0
    local total_length=${#text}
    local character=""

    # Apply the selected ANSI color escape sequence before writing characters
    printf "%b" "${color}"

    # Write each character and pause briefly to create the typing effect
    for (( index = 0; index < total_length; index++ )); do
        character="${text:index:1}"
        printf "%s" "${character}"
        sleep "${typing_delay}"
    done

    # Reset terminal formatting and end the line
    printf "%b\n" "${RESET}"
}

# Print a dynamically centered starting or section ASCII banner
print_ascii_banner() {
    local banner_title="${1:-Default Title Starting}"
    local total_width=65
    local title_length=${#banner_title}
    local padding=$(( (total_width - title_length) / 2 ))
    local leading_spaces=""
    local separator_line=""
    local index=0

    # Generate the exact amount of leading spaces for centering
    for (( index = 0; index < padding; index++ )); do
        leading_spaces+=" "
    done

    # Build the horizontal border line matching total_width
    for (( index = 0; index < total_width; index++ )); do
        separator_line+="="
    done

    # Print the top border, centered title, and bottom border using the typing effect
    print_color "${separator_line}" "${PURPLE}"
    print_color "${leading_spaces}${banner_title}" "${BOLD}${BLUE}"
    print_color "${separator_line}" "${PURPLE}"
}

# Unified message printing helper using ANSI color formatting
print_message() {
    local message_type="$1"
    local message_text="${2:-}"

    # Choose the prefix marker and ANSI color based on the message category
    case "${message_type}" in
        "error")
            print_color "[X] ${message_text}" "${BOLD}${RED}"
            ;;
        "info")
            print_color "[*] ${message_text}" "${BOLD}${BLUE}"
            ;;
        "status")
            print_color "[~] ${message_text}" "${BOLD}${MAGENTA}"
            ;;
        "success")
            print_color "[+] ${message_text}" "${BOLD}${GREEN}"
            ;;
        "warning")
            print_color "[!] ${message_text}" "${BOLD}${YELLOW}"
            ;;
        *)
            # Print plain text when the message type does not match a known category
            printf "%s\n" "${message_text}"
            ;;
    esac
}
# endregion

# region --- Main_Process ---
Main_Process_run() {
    # Clear the terminal screen before displaying startup output
    clear

    # Display the startup logo and opening banner
    logo_print_logo
    print_ascii_banner "Put your Title here"

    # Execute operational status messages
    print_message "status" "Scanning for active devices on your network"
    print_message "info" "This is an informational line"
    print_message "warning" "Please wait, this may take a few seconds"
    print_message "success" "Scan complete!"
    print_message "error" "No devices detected."

    # Display the ending banner
    print_ascii_banner "Put your ending title here"
}
# endregion

# Run Main_Process_run only when the file is executed directly rather than sourced
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    Main_Process_run "$@"
fi