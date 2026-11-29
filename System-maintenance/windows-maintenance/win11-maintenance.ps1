# ======================================================================================
# Date:             2026-09-12
# Script Name:      win11-maintenance.ps1
# Author:           omegazyph
# Updated:          2026-11-28
# Description:      Comprehensive Windows 11 system maintenance script featuring the
#                   omegazyph terminal UI, administrator elevation checks, deep temp
#                   cleanup, DNS cache reset, winget upgrades, Windows Update scans,
#                   Firefox credential backup, DISM/SFC repairs, and event log cleanup.
# ======================================================================================

#region --- Parameters ---
param (
    [string]$LogFile = "$env:USERPROFILE\Documents\win11-maintenance.log",
    [string]$BackupDir = "$env:USERPROFILE\Documents\PassVault"
)
#endregion

#region --- ANSI Color Codes ---
# Define ANSI escape sequences for colored terminal output
$ESC = [char]27
$BLUE = "$ESC[1;34m"
$BOLD = "$ESC[1m"
$CYAN = "$ESC[1;36m"
$GREEN = "$ESC[1;32m"
$MAGENTA = "$ESC[38;2;255;0;144m"
$PURPLE = "$ESC[1;35m"
$RED = "$ESC[1;31m"
$RESET = "$ESC[0m"
$YELLOW = "$ESC[1;33m"
#endregion

#region --- Logo & UI Functions ---
# Store custom ASCII logo so it renders cleanly at startup
$OMEGAZYPH_LOGO = r"""
   ___  __  __ _____ ____    _   ______     ______  _   _
  / _ \|  \/  | ____/ ___|  / \  |__  /\ \ / /  _ \| | | |
 | | | | |\/| |  _|| |  _  / _ \   / /  \ V /| |_) | |_| |
 | |_| | |  | | |__| |_| |/ ___ \ / /_   | | |  __/|  _  |
  \___/|_|  |_|_____\____/_/   \_/____|  |_| |_|   |_| |_|
                        OMEGAZYPH
"""

function Write-TypewriterText {
    <#
    .SYNOPSIS
        Print text one character at a time with a short delay for a typing effect.
    #>
    param (
        [Parameter(Mandatory = $true)]
        [string]$Text,

        [string]$Color = $CYAN,

        [int]$DelayMilliseconds = 5
    )

    # Apply the selected ANSI color before writing characters
    [Console]::Write($Color)

    # Write each character immediately so delays appear live in the terminal
    foreach ($Character in $Text.ToCharArray()) {
        [Console]::Write($Character)
        Start-Sleep -Milliseconds $DelayMilliseconds
    }

    # Reset text attributes and end the line
    [Console]::WriteLine($RESET)
}

function Write-Logo {
    <#
    .SYNOPSIS
        Print the startup ASCII logo using the typing effect and color formatting.
    #>
    param (
        [string]$LogoText = $OMEGAZYPH_LOGO,
        [string]$Color = $PURPLE
    )

    # Split the multi-line logo into individual non-empty lines
    $Lines = $LogoText -split "`r?`n"
    foreach ($Line in $Lines) {
        if (-not [string]::IsNullOrWhiteSpace($Line)) {
            Write-TypewriterText -Text "$BOLD$Color$Line$RESET" -Color "" -DelayMilliseconds 2
        }
    }
}

function Write-AsciiBanner {
    <#
    .SYNOPSIS
        Print a dynamically centered ASCII banner matching the omegazyph terminal width.
    #>
    param (
        [string]$BannerTitle = "Default Title Starting"
    )

    # Set total character width for the banner border
    $TotalWidth = 65

    # Calculate leading spaces needed to center the title inside the banner width
    $TitleLength = $BannerTitle.Length
    $Padding = [Math]::Max(0, [Math]::Floor(($TotalWidth - $TitleLength) / 2))
    $Spaces = " " * $Padding

    # Build the horizontal border line
    $SeparatorLine = "=" * $TotalWidth

    # Print top border, centered title, and bottom border
    Write-TypewriterText -Text "$PURPLE$SeparatorLine$RESET" -Color "" -DelayMilliseconds 2
    Write-TypewriterText -Text "$BOLD$BLUE$Spaces$BannerTitle$RESET" -Color "" -DelayMilliseconds 5
    Write-TypewriterText -Text "$PURPLE$SeparatorLine$RESET" -Color "" -DelayMilliseconds 2
}

function Write-MaintenanceLog {
    <#
    .SYNOPSIS
        Append a timestamped entry to the maintenance log file.
    #>
    param (
        [Parameter(Mandatory = $true)]
        [string]$EntryText
    )

    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $FormattedEntry = "$Timestamp - $EntryText"
    Add-Content -Path $LogFile -Value $FormattedEntry -ErrorAction SilentlyContinue
}

function Write-StatusMessage {
    <#
    .SYNOPSIS
        Unified message printing and logging function using ANSI color formatting.
    #>
    param (
        [Parameter(Mandatory = $true)]
        [ValidateSet("error", "info", "status", "success", "warning")]
        [string]$MessageType,

        [Parameter(Mandatory = $true)]
        [string]$MessageText
    )

    # Write plain text entry to the persistent log file
    Write-MaintenanceLog -EntryText "[$($MessageType.ToUpper())] $MessageText"

    # Choose the prefix marker and ANSI color based on the message type
    switch ($MessageType) {
        "error" {
            Write-TypewriterText -Text "$BOLD$RED[X] $MessageText$RESET" -Color ""
        }
        "info" {
            Write-TypewriterText -Text "$BOLD$BLUE[*] $MessageText$RESET" -Color ""
        }
        "status" {
            Write-TypewriterText -Text "$BOLD$MAGENTA[~] $MessageText$RESET" -Color ""
        }
        "success" {
            Write-TypewriterText -Text "$BOLD$GREEN[+] $MessageText$RESET" -Color ""
        }
        "warning" {
            Write-TypewriterText -Text "$BOLD$YELLOW[!] $MessageText$RESET" -Color ""
        }
    }
}
#endregion

#region --- Privilege & Environment Setup ---
# Set console window title
$Host.UI.RawUI.WindowTitle = "win11-maintenance | omegazyph"

# Clear terminal screen for a clean startup display
Clear-Host

# Render startup logo and title banner
Write-Logo
Write-AsciiBanner -BannerTitle "Windows 11 System Maintenance"

# Verify whether the current PowerShell session has Administrator privileges
$CurrentIdentity = [Security.Principal.WindowsIdentity]::GetCurrent()
$Principal = New-Object Security.Principal.WindowsPrincipal($CurrentIdentity)
$IsAdmin = $Principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $IsAdmin) {
    Write-StatusMessage -MessageType "warning" -MessageText "Administrator privileges required. Requesting UAC elevation..."
    try {
        Start-Process -FilePath "powershell.exe" `
            -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" -LogFile `"$LogFile`" -BackupDir `"$BackupDir`"" `
            -Verb RunAs `
            -ErrorAction Stop
    }
    catch {
        Write-StatusMessage -MessageType "error" -MessageText "Elevation cancelled or failed: $($_.Exception.Message)"
        Pause
    }
    exit
}

# Ensure the log file parent directory exists before logging begins
$LogParentDir = Split-Path -Path $LogFile -Parent
if ($LogParentDir -and (-not (Test-Path -Path $LogParentDir))) {
    New-Item -ItemType Directory -Path $LogParentDir -Force | Out-Null
}

Write-StatusMessage -MessageType "info" -MessageText "Administrator session confirmed."
Write-StatusMessage -MessageType "info" -MessageText "Logging maintenance session to: $LogFile"
#endregion

#region --- 1. Deep System Cleaning ---
Write-AsciiBanner -BannerTitle "[1/8] Deep System Cleaning"
Write-StatusMessage -MessageType "status" -MessageText "Clearing Recycle Bin and temporary folders..."

# Clear Recycle Bin without prompting
Clear-RecycleBin -Confirm:$false -ErrorAction SilentlyContinue

# Define temporary and prefetch paths to purge
$TempTargets = @(
    "$env:TEMP\*",
    "C:\Windows\Temp\*",
    "C:\Windows\Prefetch\*"
)

foreach ($TargetPath in $TempTargets) {
    Remove-Item -Path $TargetPath -Recurse -Force -ErrorAction SilentlyContinue
}

Write-StatusMessage -MessageType "success" -MessageText "Temporary files, prefetch, and Recycle Bin cleared."

# Run Disk Cleanup using saved preset /sagerun:1 if available
if (Get-Command -Name "cleanmgr.exe" -ErrorAction SilentlyContinue) {
    Write-StatusMessage -MessageType "status" -MessageText "Running Disk Cleanup (/sagerun:1)..."
    Start-Process -FilePath "cleanmgr.exe" -ArgumentList "/sagerun:1" -Wait -ErrorAction SilentlyContinue
    Write-StatusMessage -MessageType "success" -MessageText "Disk Cleanup completed."
}
#endregion

#region --- 2. Network Flush & Refresh ---
Write-AsciiBanner -BannerTitle "[2/8] Network Flush & Refresh"
Write-StatusMessage -MessageType "status" -MessageText "Flushing DNS resolver cache and re-registering adapters..."

ipconfig /flushdns | Out-Null
ipconfig /registerdns | Out-Null

Write-StatusMessage -MessageType "success" -MessageText "DNS cache flushed and network registration triggered."
#endregion

#region --- 3. Application Updates (Winget) ---
Write-AsciiBanner -BannerTitle "[3/8] Application Updates (Winget)"

if (Get-Command -Name "winget.exe" -ErrorAction SilentlyContinue) {
    try {
        Write-StatusMessage -MessageType "status" -MessageText "Refreshing winget source indexes..."
        winget source update | Out-Null

        Write-StatusMessage -MessageType "status" -MessageText "Upgrading standard winget packages..."
        winget upgrade --all --include-unknown --accept-package-agreements --accept-source-agreements

        Write-StatusMessage -MessageType "status" -MessageText "Upgrading Microsoft Store packages via winget..."
        winget upgrade --all --source msstore --include-unknown --accept-package-agreements --accept-source-agreements

        Write-StatusMessage -MessageType "success" -MessageText "Winget application upgrade pass completed."
    }
    catch {
        Write-StatusMessage -MessageType "error" -MessageText "Winget encountered an error: $($_.Exception.Message)"
    }
}
else {
    Write-StatusMessage -MessageType "warning" -MessageText "winget.exe was not found on this system; skipping package upgrades."
}
#endregion

#region --- 4. Windows OS Update Trigger ---
Write-AsciiBanner -BannerTitle "[4/8] Windows OS Update Scan"
Write-StatusMessage -MessageType "status" -MessageText "Triggering Windows Update detection scan..."

try {
    $AutoUpdate = New-Object -ComObject Microsoft.Update.AutoUpdate
    $AutoUpdate.DetectNow()
    Start-Process -FilePath "ms-settings:windowsupdate" -ErrorAction SilentlyContinue
    Write-StatusMessage -MessageType "success" -MessageText "Windows Update scan triggered and Settings page opened."
}
catch {
    Write-StatusMessage -MessageType "error" -MessageText "Unable to trigger Windows Update scan: $($_.Exception.Message)"
}
#endregion

#region --- 5. Firefox Profile Vault Backup ---
Write-AsciiBanner -BannerTitle "[5/8] Firefox Credential Backup"
Write-StatusMessage -MessageType "status" -MessageText "Searching for Firefox *.default-release profile..."

$FirefoxProfiles = Get-ChildItem -Path "$env:APPDATA\Mozilla\Firefox\Profiles\*.default-release" -Directory -ErrorAction SilentlyContinue

if ($FirefoxProfiles) {
    if (-not (Test-Path -Path $BackupDir)) {
        New-Item -ItemType Directory -Path $BackupDir -Force | Out-Null
    }

    foreach ($Profile in $FirefoxProfiles) {
        $FilesToBackup = @("logins.json", "key4.db")
        foreach ($FileName in $FilesToBackup) {
            $SourceFile = Join-Path -Path $Profile.FullName -ChildPath $FileName
            if (Test-Path -Path $SourceFile) {
                Copy-Item -Path $SourceFile -Destination $BackupDir -Force -ErrorAction SilentlyContinue
            }
        }
    }

    Write-StatusMessage -MessageType "success" -MessageText "Firefox credential files backed up to: $BackupDir"
}
else {
    Write-StatusMessage -MessageType "warning" -MessageText "No Firefox *.default-release profile found; skipping backup."
}
#endregion

#region --- 6. System Image Repair (DISM) ---
Write-AsciiBanner -BannerTitle "[6/8] System Image Repair (DISM)"
Write-StatusMessage -MessageType "status" -MessageText "Running DISM component store health check and restore (this may take several minutes)..."

DISM /Online /Cleanup-Image /RestoreHealth

Write-StatusMessage -MessageType "success" -MessageText "DISM image repair completed."
#endregion

#region --- 7. System File Integrity Check (SFC) ---
Write-AsciiBanner -BannerTitle "[7/8] System File Checker (SFC)"
Write-StatusMessage -MessageType "status" -MessageText "Running System File Checker (sfc /scannow)..."

sfc /scannow

Write-StatusMessage -MessageType "success" -MessageText "System File Checker completed."
#endregion

#region --- 8. Event Log Clearing ---
Write-AsciiBanner -BannerTitle "[8/8] Event Log Cleanup"
Write-StatusMessage -MessageType "status" -MessageText "Clearing non-empty Windows Event Logs..."

$EventLogs = Get-WinEvent -ListLog * -ErrorAction SilentlyContinue | Where-Object { $_.RecordCount -gt 0 }
foreach ($Log in $EventLogs) {
    try {
        $LogSession = [System.Diagnostics.Eventing.Reader.EventLogSession]::GlobalSession
        $LogSession.ClearLog($Log.LogName)
    }
    catch {
        # Skip event logs locked by active Windows services
    }
}

Write-StatusMessage -MessageType "success" -MessageText "Event log cleanup completed."
#endregion

#region --- Completion ---
Write-AsciiBanner -BannerTitle "Maintenance Complete"
Write-StatusMessage -MessageType "success" -MessageText "All maintenance tasks finished. System is optimized."

Pause
#endregion
