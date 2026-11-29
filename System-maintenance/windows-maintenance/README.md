# Windows 11 System Maintenance Suite 🛡️

**Author:** Omegazyph  
**Date:** September 12, 2026  
**Updated:** November 29, 2026  
**Version:** v1.1.0  
**Platform:** Windows 11 (PowerShell & Batch)  

## 📖 Description

`win11-maintenance.ps1` and `run_maintenance.bat` form an automated system maintenance suite for Windows 11 environments. It handles deep cleaning, network cache refreshes, `winget` package upgrades, Windows Update scans, profile backups, system image and file integrity checks, event log cleanup, and session logging (`C:\Users\omega\Documents\win11-maintenance.log`).

`run_maintenance.bat` provides a standalone launcher outside of VS Code that automatically requests Administrator elevation (`RunAs`) so background tools like `git.exe`, `bash.exe`, or PowerShell aren't locked inside an active editor session.

## 🚀 Key Features & Workflow

The script executes an 8-stage automated maintenance routine:

1. **Deep System Cleaning:**
   * Clears the Windows Recycle Bin and temporary/prefetch folders.
   * Runs Disk Cleanup (`/sagerun:1`).
2. **Network Flush & Refresh:**
   * Flushes the DNS resolver cache (`ipconfig /flushdns`) and triggers network adapter registration (`ipconfig /registerdns`).
3. **Application Updates (Winget):**
   * Refreshes source indexes and upgrades available `winget` packages (and checks Microsoft Store packages via `winget`).
4. **Windows OS Update Scan:**
   * Triggers a Windows Update detection scan and opens the Windows Update settings page.
5. **Firefox Credential Backup:**
   * Searches for a Firefox `*.default-release` profile and backs up credential/profile files when present.
6. **System Image Repair (DISM):**
   * Runs `DISM /Online /Cleanup-Image /RestoreHealth` to repair the component store.
7. **System File Checker (SFC):**
   * Runs `sfc /scannow` to verify and repair protected Windows system files.
8. **Event Log Cleanup:**
   * Clears non-empty Windows Event Logs at the end of the run and finishes with the `Maintenance Complete` summary.

---

## 🛠️ Prerequisites & Execution

* **Operating System:** Windows 11
* **Permissions:** Administrator privileges are required. `run_maintenance.bat` checks for an elevated session and relaunches with UAC elevation if needed.

### Recommended Execution (`run_maintenance.bat` Outside VS Code)

1. Close VS Code and any open Git Bash or terminal windows so files such as `git.exe` or `bash.exe` are not locked during upgrades.
2. Double-click `run_maintenance.bat` (or run it from a terminal) and approve the Administrator / UAC prompt.
3. Review console output and check `C:\Users\omega\Documents\win11-maintenance.log` once the run completes.

### Direct PowerShell Execution

1. Open an elevated PowerShell window.
2. Navigate to the project folder:

   ```powershell
   cd "C:\Path\To\Your\ScriptFolder"
   ```

3. Run the script:

   ```powershell
   powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\win11-maintenance.ps1"
   ```

### Troubleshooting Notes (`winget`, WSL, and File Locks)

* **Source index errors (`0x8a15000f`):** Re-register the source package if needed with `Add-AppxPackage -Path "https://cdn.winget.microsoft.com/cache/source.msix"` (and run it in the elevated admin profile if `winget source update` fails there).
* **Microsoft Store DNS errors (`WinHttpSendRequest: 12007` / `0x80072ee7`):** Target `--source winget` explicitly (for example, `winget upgrade --id <Package.Id> --source winget`) or flush DNS / check `msstore` source reachability if `msstore` fails to resolve.
* **Git file locks (`exit code: 1`):** Close VS Code and Git Bash/terminal sessions before upgrading `Git.Git`.
* **WSL updates (`0x80070002`):** Use `wsl --update` directly if upgrading WSL, pin `Microsoft.WSL` in `winget` (`winget pin add --id Microsoft.WSL --blocking --source winget`) to skip it, or remove the `Microsoft.WSL` AppX package if unused.
* **Installer technology blocks:** Packages whose installer packaging changes between versions (such as `Microsoft.PowerShell` `7.6.10.0` to `7.7.0.0`) may require uninstall/reinstall or pinning if skipped.

---

## 📁 Project Structure

```text
win11-maintenance/
├── run_maintenance.bat          # Elevated standalone launcher (requests Admin / RunAs)
├── win11-maintenance.ps1        # Main 8-stage Windows 11 maintenance script
└── README.md                    # Project documentation
```

## 📅 Development History

* **v1.1.0:** Added standalone elevated `run_maintenance.bat` launcher, documented the 8-stage maintenance flow and session log path, and added `winget` / WSL / file-lock troubleshooting notes.
* **v1.0.0:** Initial release featuring automated cleaning, network flushing, `winget` upgrades, Windows Update scan, Firefox profile backup check, DISM/SFC checks, and event log clearing.
