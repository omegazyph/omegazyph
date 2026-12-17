#!/bin/bash
##########################################################################
# Date:         2026-02-23
# Script Name:  server_backup_sync.sh
# Author:       omegazyph
# Updated:      2026-12-17
# Description:  Syncs the primary user directory to a 1TB secondary drive
#               with a dated safety archive, mirrors that backup to a
#               2TB external permanent vault when mounted, and prunes logs
#               older than 30 days using grouped output redirection.
##########################################################################

set -u

# --- PATH CONFIGURATION ---
SOURCE="/home/wayne1/"
SECONDARY_DRIVE="/mnt/storage_1tb/wayne1_backup/"

# Update this path once you plug in the 2TB drive and check 'lsblk'
EXTERNAL_DRIVE="/mnt/vault_2tb/permanent_vault/"
ARCHIVE_DIR="/mnt/storage_1tb/Archive/$(date +%Y-%m-%d)"
LOG_DIR="/home/wayne1/Backups/logs"
LOG_FILE="${LOG_DIR}/sync_$(date +%Y-%m-%d_%H-%M-%S).log"

# Ensure the log directory exists before writing output
mkdir -p "${LOG_DIR}"

{
    echo "----------------------------------------------------"
    echo "Server Backup Started: $(date)"
} > "${LOG_FILE}"

# --- STEP 1: Internal 1TB Backup (The Organized Mirror) ---
# Check the mount point before syncing so data never lands on the root drive
if mountpoint -q "/mnt/storage_1tb"; then
    {
        echo "Status: 1TB Secondary drive detected at /mnt/storage_1tb"
        mkdir -p "${SECONDARY_DRIVE}"
        mkdir -p "${ARCHIVE_DIR}"

        # MIRROR MODE: Checksum-based sync.
        # -a: Archive mode (preserves permissions, timestamps, and directory layout)
        # -v: Verbose output
        # -z: Compress file data during transfer
        # -c: Checksum comparison instead of relying only on size and timestamp
        # --delete: Removes files from backup if they are no longer in source
        # --backup-dir: Stores removed or overwritten files in a dated folder
        rsync -avzc --delete \
            --backup --backup-dir="${ARCHIVE_DIR}" \
            --exclude={".cache/","*.tmp",".local/share/Trash/"} \
            "${SOURCE}" "${SECONDARY_DRIVE}"
    } >> "${LOG_FILE}" 2>&1

    # --- STEP 2: External 2TB Backup (The Permanent Vault) ---
    if mountpoint -q "/mnt/vault_2tb"; then
        {
            echo "Status: 2TB External detected. Running Permanent Sync..."
            mkdir -p "${EXTERNAL_DRIVE}"

            # Additive sync without --delete so files stay in the vault
            rsync -avzc "${SECONDARY_DRIVE}" "${EXTERNAL_DRIVE}"
        } >> "${LOG_FILE}" 2>&1
    else
        echo "Notice: 2TB External not detected. Skipping Step 2." >> "${LOG_FILE}"
    fi
else
    {
        echo "CRITICAL ERROR: /mnt/storage_1tb NOT found. Backup aborted."
        echo "Server Backup Aborted: $(date)"
        echo "----------------------------------------------------"
    } >> "${LOG_FILE}"
    exit 1
fi

# --- STEP 3: Housekeeping ---
{
    # Remove log files older than 30 days from the active log directory
    find "${LOG_DIR}" -name "sync_*.log" -type f -mtime +30 -delete
    echo "Server Backup Finished: $(date)"
    echo "----------------------------------------------------"
} >> "${LOG_FILE}" 2>&1
