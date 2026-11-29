@echo off
REM ============================================================================
REM Script Name   : run_maintenance.bat
REM Author        : omegazyph
REM Date Created  : 2026-11-28
REM Last Updated  : 2026-11-28
REM Description   : Elevated batch launcher that requests Administrator privileges
REM                 and executes win11-maintenance.ps1 outside of VS Code.
REM ============================================================================

setlocal EnableDelayedExpansion

REM Set the console window title for easy identification
title OMEGAZYPH - Windows 11 Maintenance Launcher

REM Define the target PowerShell script path relative to this batch file's folder
set "SCRIPT_DIRECTORY=%~dp0"
set "TARGET_SCRIPT=%SCRIPT_DIRECTORY%win11-maintenance.ps1"

REM Check whether the current session already holds Administrator privileges
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [*] Requesting Administrator privileges...
    REM Relaunch this exact batch file with elevation via PowerShell Start-Process
    powershell.exe -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)

REM Verify that win11-maintenance.ps1 exists in the same directory before launching
if not exist "%TARGET_SCRIPT%" (
    echo [!] ERROR: Could not locate win11-maintenance.ps1 in:
    echo     "%SCRIPT_DIRECTORY%"
    echo.
    pause
    exit /b 1
)

REM Execute the PowerShell maintenance script with ExecutionPolicy Bypass
echo [+] Administrator session active. Launching win11-maintenance.ps1...
echo.
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%TARGET_SCRIPT%"

REM Capture the exit code from PowerShell and exit cleanly
set "EXIT_CODE=%errorlevel%"
exit /b %EXIT_CODE%