# Server Backup Sync (`server_backup_sync.sh`)

Automated daily backup and archival script for `/home/wayne1/`, designed to mirror files to a local 1TB secondary drive with dated safety archives, replicate to an external 2TB vault drive when mounted, and automatically prune old log files.

---

## Directory Structure

```text
/home/wayne1/Backups/
├── README.md
├── logs/
│   └── sync_YYYY-MM-DD_HH-MM-SS.log
└── scripts/
    └── server_backup_sync.sh
```

### Target Storage Paths

* **Source Directory:** `/home/wayne1/`
* **1TB Mirror Destination:** `/mnt/storage_1tb/wayne1_backup/`
* **1TB Dated Safety Archive:** `/mnt/storage_1tb/Archive/YYYY-MM-DD/`
* **2TB Permanent Vault:** `/mnt/vault_2tb/permanent_vault/`

---

## How It Works

1. **Mount Verification & Mirror Sync (Step 1)**

   * Checks that `/mnt/storage_1tb` is mounted (`mountpoint -q`) before writing any data so backups never spill onto the root OS drive.
   * Runs `rsync -avzc --delete` with `--backup --backup-dir` so deleted or overwritten files are preserved in a dated archive folder (`/mnt/storage_1tb/Archive/YYYY-MM-DD`).
   * Excludes transient directories and temporary files (`.cache/`, `*.tmp`, `.local/share/Trash/`).

2. **External 2TB Vault Replication (Step 2)**

   * Checks if `/mnt/vault_2tb` is mounted.
   * If mounted, runs an additive `rsync -avzc` (without `--delete`) from the 1TB mirror to `/mnt/vault_2tb/permanent_vault/` so historical files remain preserved in the vault.
   * If not mounted, logs a notice and skips Step 2 safely.

3. **Log Housekeeping (Step 3)**

   * Uses a unified `LOG_DIR` (`/home/wayne1/Backups/logs`) for both writing and cleanup.
   * Automatically deletes `sync_*.log` files older than 30 days (`find ... -mtime +30 -delete`).

---

## Cron Schedule

The backup runs automatically every day at **2:00 AM**:

```cron
0 2 * * * /home/wayne1/Backups/scripts/server_backup_sync.sh
```

To view or edit your user crontab:

```bash
crontab -l
crontab -e
```

---

## Manual Execution & Monitoring

### Run Manually

```bash
/home/wayne1/Backups/scripts/server_backup_sync.sh
```

*(Ensure the script has executable permissions via `chmod +x /home/wayne1/Backups/scripts/server_backup_sync.sh`.)*

### Monitor a Running Backup

Check active `rsync` processes:

```bash
ps aux | grep rsync
```

Watch the latest log file in real time:

```bash
ls -lt /home/wayne1/Backups/logs/ | head -n 5
tail -f /home/wayne1/Backups/logs/<latest_log_filename>
```

### Verify Completed Runs

Check the end of the newest log file for `Server Backup Finished:`:

```bash
tail -n 30 /home/wayne1/Backups/logs/<latest_log_filename>
```
