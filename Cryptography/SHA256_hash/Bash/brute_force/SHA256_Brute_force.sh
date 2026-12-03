#!/usr/bin/env bash

# ==========================================================================================
# Date:         2026-01-03
# Script Name:  Hash_Cracker_v1.sh
# Author:       omegazyph
# Updated:      2026-11-30
# Description:  Dictionary-based SHA-256 hash cracker that loads one or more target hashes
#               from inputhash.txt and tests candidate passwords from password_list.txt
#               in the script directory.
# File Structure:
#   hash-tools/
#     └── Hash_Cracker_v1.sh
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
print_logo() {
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
    # Resolve the directory containing this script so local files stay anchored
    local script_directory=""
    script_directory="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

    # Visual Header
    print_ascii_banner "SHA-256 BRUTE_FORCE v1.3"

    # Configuration for local input files
    local wordlist_file="${script_directory}/password_list.txt"
    local input_hash_file="${script_directory}/inputhash.txt"

    # Pre-Flight System Check: verify both required files exist
    if [[ ! -f "${wordlist_file}" ]]; then
        print_message "error" "Wordlist (${wordlist_file}) is missing."
        return 1
    fi

    if [[ ! -f "${input_hash_file}" ]]; then
        print_message "error" "Target hash file (${input_hash_file}) is missing."
        return 1
    fi

    # Load all non-empty, non-comment target hashes from inputhash.txt
    local target_hashes=()
    local raw_hash_line=""
    local clean_hash=""

    while IFS= read -r raw_hash_line || [[ -n "${raw_hash_line}" ]]; do
        clean_hash="$(printf "%s" "${raw_hash_line}" | tr -d '\r' | awk '{print $1}' | tr '[:upper:]' '[:lower:]')"

        # Skip blank lines and comment lines
        if [[ -z "${clean_hash}" || "${clean_hash:0:1}" == "#" ]]; then
            continue
        fi

        target_hashes+=("${clean_hash}")
    done < "${input_hash_file}"

    local total_targets=${#target_hashes[@]}

    if [[ "${total_targets}" -eq 0 ]]; then
        print_message "error" "No valid target hashes found in ${input_hash_file}."
        return 1
    fi

    print_message "status" "Starting Brute Force..."
    print_message "info" "Loaded ${total_targets} target hash(es) from ${input_hash_file}"

    local hash_index=0
    for (( hash_index = 0; hash_index < total_targets; hash_index++ )); do
        print_message "info" "Target [$((hash_index + 1))]: ${target_hashes[$hash_index]}"
    done
    printf "\n"

    # Brute Force Loop: test each candidate password against all loaded target hashes
    local raw_word=""
    local clean_word=""
    local hash_with_newline=""
    local hash_without_newline=""
    local attempt_count=0
    local matched_count=0
    local current_target=""

    while IFS= read -r raw_word || [[ -n "${raw_word}" ]]; do
        attempt_count=$((attempt_count + 1))

        # Remove Windows carriage returns and trim leading/trailing whitespace
        clean_word="$(printf "%s" "${raw_word}" | tr -d '\r' | xargs)"

        # Skip empty lines after sanitization
        if [[ -z "${clean_word}" ]]; then
            continue
        fi

        # Generate both newline-terminated and raw byte-stream SHA-256 digests
        hash_with_newline="$(printf "%s\n" "${clean_word}" | sha256sum | awk '{print $1}')"
        hash_without_newline="$(printf "%s" "${clean_word}" | sha256sum | awk '{print $1}')"

        for (( hash_index = 0; hash_index < total_targets; hash_index++ )); do
            current_target="${target_hashes[$hash_index]}"

            # Skip targets already cracked earlier in this run
            if [[ -z "${current_target}" ]]; then
                continue
            fi

            if [[ "${hash_with_newline}" == "${current_target}" || "${hash_without_newline}" == "${current_target}" ]]; then
                matched_count=$((matched_count + 1))
                target_hashes[hash_index]=""

                printf "\n"
                print_message "success" "Match Found on attempt ${attempt_count}!"
                printf "%s\n" "------------------------------------------------"
                print_message "info" "Password: ${clean_word}"
                print_message "info" "Hash:     ${current_target}"
                printf "%s\n" "------------------------------------------------"
                printf "\n"

                # Stop early once every target hash has been matched
                if [[ "${matched_count}" -eq "${total_targets}" ]]; then
                    break 2
                fi
            fi
        done
    done < "${wordlist_file}"

    # Summary of results
    if [[ "${matched_count}" -eq 0 ]]; then
        print_message "warning" "No matches found in ${wordlist_file} (${attempt_count} lines checked)."
    elif [[ "${matched_count}" -lt "${total_targets}" ]]; then
        print_message "warning" "Cracked ${matched_count} of ${total_targets} target hashes (${attempt_count} lines checked)."
    else
        print_message "success" "All ${total_targets} target hashes cracked (${attempt_count} lines checked)."
    fi

    printf "\n"
    print_message "status" "Process Complete."
    printf "\n"

    if [[ "${matched_count}" -eq 0 ]]; then
        return 1
    fi

    return 0
}
# endregion

# Run Main_Process_run only when the file is executed directly rather than sourced
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    # Clear the terminal screen before displaying startup output
    clear

    # Display startup branding and run the main process
    print_logo
    Main_Process_run "$@"
    exit $?
fi