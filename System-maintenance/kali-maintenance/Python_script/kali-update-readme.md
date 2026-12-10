# Kali Update (`Kali_Update.py`)

## Overview

`Kali_Update.py` is a Python update and maintenance utility built for **Kali Linux Live with persistence**. It checks available disk space, clears leftover `dpkg` frontend locks, checks graphical desktop packages (`xinit`, `xorg`, `kali-desktop-xfce`), runs distribution upgrades and cleanup steps, streams live command output, and tracks how long each step takes.

## Features

* **Environment & Lock Recovery**: Checks free space on `/` (warns when under `3 GB`) and removes `/var/lib/dpkg/lock-frontend` before running `dpkg --configure -a` if a lock file is found.
* **Four-Step Update & Cleanup Workflow**:
  1. Updates package lists (`apt update`).
  2. Verifies graphical dependencies (`xinit`, `xorg`, `kali-desktop-xfce`).
  3. Performs a full distribution upgrade (`apt dist-upgrade -y`).
  4. Cleans up unused packages and package cache (`apt autoremove -y && sudo apt autoclean`).
* **Live Streaming Output & Timers**: Streams command output line by line to the terminal and prints elapsed execution time for each step.
* **Root Privilege Check**: Verifies `os.geteuid() != 0` and prompts you to run with `sudo` if root access is missing.

## How to Run

Open a terminal in your Kali Linux Live persistence session and run:

```bash
sudo python3 Kali_Update.py
```

## Project Structure

```text
kali_updater/
|-- Kali_Update.py
|-- README.md
```

## Notes

* Make sure network and DNS resolution are working before running so `apt update` can reach repositories cleanly.
* Built specifically for persistent live sessions alongside `update_kali.sh` for general system and security database maintenance.

## Credits

* Created by **omegazyph**.