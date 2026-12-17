#!/bin/bash
# Date: 2026-02-23
# Script Name: server_backup_sync.sh
# Author: omegazyph
# Updated: 2026-04-03
# Description: Syncs Crucial OS drive to 1TB Secondary (sdb).
# Internal is a mirror with safety archive; External 2TB is a permanent vault.

# --- PATH CONFIGURATION ---
SOURCE="/home/wayne1/"
SECONDARY_DRIVE="/mnt/storage_1tb/wayne1_backup/"

# Update this path once you plug in the 2TB drive and check 'lsblk'
EXTERNAL_DRIVE="/mnt/vault_2tb/permanent_vault/" 
ARCHIVE_DIR="/mnt/storage_1tb/Archive/$(date +%Y-%m-%d)"
LOG_FILE="/home/wayne1/Backups/logs/sync_$(date +%Y-%m-%d_%H-%M-%S).log"

# Ensure log directory exists
mkdir -p "/home/wayne1/Backups/logs"

echo "----------------------------------------------------" > "$LOG_FILE"
echo "Server Backup Started: $(date)" >> "$LOG_FILE"

# --- STEP 1: Internal 1TB Backup (The Organized Mirror) ---
# Checking the specific mount point from your lsblk output
if mountpoint -q "/mnt/storage_1tb"; then
    echo "Status: 1TB Secondary drive detected at /mnt/storage_1tb" >> "$LOG_FILE"
    mkdir -p "$SECONDARY_DRIVE"
    mkdir -p "$ARCHIVE_DIR"

    # MIRROR MODE: Checksum-based sync. 
    # -a: Archive (keeps folders like Documents/Pictures organized)
    # -c: Checksum (MD5-style verification)
    # --delete: Removes files from backup if they are gone from source
    # --backup-dir: Saves those deleted files in a dated folder for safety
    rsync -avzc --delete \
    --backup --backup-dir="$ARCHIVE_DIR" \
    --exclude={".cache/","*.tmp",".local/share/Trash/"} \
    "$SOURCE" "$SECONDARY_DRIVE" >> "$LOG_FILE" 2>&1
    
    # --- STEP 2: External 2TB Backup (The Permanent Vault) ---
    if mountpoint -q "/mnt/vault_2tb"; then
        echo "Status: 2TB External detected. Running Permanent Sync..." >> "$LOG_FILE"
        mkdir -p "$EXTERNAL_DRIVE"
        # Additive sync: No --delete. Everything stays forever.
        rsync -avzc "$SECONDARY_DRIVE" "$EXTERNAL_DRIVE" >> "$LOG_FILE" 2>&1
    else
        echo "Notice: 2TB External not detected. Skipping Step 2." >> "$LOG_FILE"
    fi

else
    echo "CRITICAL ERROR: /mnt/storage_1tb NOT found. Backup aborted." >> "$LOG_FILE"
    exit 1
fi

#--- Step 3: Housekeeping ---
# keep only the last 30 days of logs to save space
find /home/wayne1/backups/logs/ -name "sync_*.log" -type f -mtime +30 -delete

echo "Server Backup Finished: $(date)" >> "$LOG_FILE"
echo "----------------------------------------------------" >> "$LOG_FILE"