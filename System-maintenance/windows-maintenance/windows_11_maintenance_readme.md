# Windows 11 System Maintenance (`win11-maintenance`)

**Author:** omegazyph  
**Last Updated:** 2026-12-04  

A comprehensive, modular PowerShell and Batch maintenance suite for Windows 11 designed for multi-account setups (standard user + separate Administrator account). It features a custom terminal interface, single-elevation launching, cross-account deep cleanup, package management, system image/file integrity repairs, and automated session logging.

---

## Repository Files

* **`run_maintenance.bat`**: Elevated batch launcher that checks for Administrator rights, requests User Account Control (UAC) elevation once, and executes `win11-maintenance.ps1` with `ExecutionPolicy Bypass`.
* **`win11-maintenance.ps1`**: The core PowerShell maintenance script organized into modular `#region` blocks with custom ANSI color formatting and typewriter terminal output.

---

## Features & Maintenance Workflow

When launched via `run_maintenance.bat`, the script executes the following sequence:

### 1. `[1/8] Deep System Cleaning`
* **All-User Recycle Bin Cleanup:** Iterates across all local fixed drives (`DriveType = 3`) and clears deleted contents inside every user Security Identifier (`SID`) subfolder under `$Recycle.Bin`—ensuring both standard user and Administrator Recycle Bins are emptied regardless of which account launched the script.
* **Unlocked Prefetch Cleanup:** Removes unlocked `.pf` trace files in `C:\Windows\Prefetch` while safely skipping active kernel/system locks.
* **System & Multi-User Cache Cleanup:** Temporarily stops `wuauserv`, `bits`, and `dosvc` to clear update caches, cleans system-wide temp/error-reporting directories, and iterates through every non-system profile in `C:\Users` to wipe user temp and crash dump folders before restarting services:
  * `C:\Windows\Temp`
  * `C:\Windows\SoftwareDistribution\Download`
  * `C:\ProgramData\Microsoft\Windows\DeliveryOptimization\Cache`
  * `C:\ProgramData\Microsoft\Windows\WER\ReportArchive` & `ReportQueue`
  * `C:\Users\<User>\AppData\Local\Temp`
  * `C:\Users\<User>\AppData\Local\CrashDumps`
* **Disk Cleanup:** Runs `cleanmgr.exe /sagerun:1` using your saved Disk Cleanup preset.

### 2. `[2/8] Network Flush & Refresh`

* Flushes the local DNS resolver cache (`ipconfig /flushdns`) and triggers dynamic DNS registration (`ipconfig /registerdns`).

### 3. `[3/8] Application Updates (Winget)`

* Updates `winget` source indexes and upgrades installed desktop and Microsoft Store packages (`--include-unknown --accept-package-agreements --accept-source-agreements`) while respecting existing `winget` package pins (such as `--blocking` pins).

### 4. `[4/8] Windows OS Update Scan`

* Triggers a background Windows Update detection scan via the `Microsoft.Update.AutoUpdate` COM object and opens the Windows Update Settings page (`ms-settings:windowsupdate`).

### 5. `[5/8] Firefox Credential Backup`

* Searches for `*.default-release` Firefox profiles and backs up `logins.json` and `key4.db` to `$BackupDir` (skips cleanly if no profile exists under the active elevated user context).

### 6. `[6/8] System Image Repair (DISM)`

* Runs `DISM /Online /Cleanup-Image /RestoreHealth` to verify and repair the Windows Component Store.

### 7. `[7/8] System File Checker (SFC)`

* Runs `sfc /scannow` to verify and restore protected Windows system files.

### 8. `[8/8] Event Log Cleanup`

* Clears non-empty Windows Event Logs via `EventLogSession.ClearLog()` and logs any protected system logs that cannot be cleared.

---

## Usage

1. Place `run_maintenance.bat` and `win11-maintenance.ps1` in the same folder.
2. Double-click **`run_maintenance.bat`** (or run it from a terminal).
3. Approve the **User Account Control (UAC)** prompt by entering your Administrator credentials.
4. Allow Steps `[1/8]` through `[8/8]` to complete (DISM and SFC may take several minutes).
5. Press **Enter** at the `Maintenance Complete` prompt to exit.

### Optional Script Parameters

You can override the default log and backup paths when calling `win11-maintenance.ps1`:

```powershell
.\win11-maintenance.ps1 -LogFile "D:\Logs\win11-maintenance.log" -BackupDir "D:\Backups\PassVault"
```

* **`-LogFile`**: Path to the persistent timestamped maintenance log (defaults to `$env:USERPROFILE\Documents\win11-maintenance.log`).
* **`-BackupDir`**: Destination directory for Firefox vault files (defaults to `$env:USERPROFILE\Documents\PassVault`).

---

## Notes & Troubleshooting

* **Always launch via `run_maintenance.bat`:** Running `win11-maintenance.ps1` directly from a non-elevated session triggers an extra UAC prompt, and dismissing or timing out that prompt logs `Elevation cancelled or failed`.
* **Disk Cleanup Preset (`/sagerun:1`):** If Disk Cleanup hasn't been configured on a machine yet, run `cleanmgr.exe /sageset:1` once as Administrator, select the categories you want cleaned automatically, and click **OK**.
* **Service Start Warnings (`bits`):** Seeing `WARNING: Waiting for service 'Background Intelligent Transfer Service (bits)' to start...` during Step `[1/8]` is normal while Windows restarts the service after clearing `SoftwareDistribution\Download`.
