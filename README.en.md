<p align="center">
  <img src="logo.png" width="180" alt="Select-to-Copy icon">
</p>

<h1 align="center">Select-to-Copy</h1>

<p align="center">
  Copy selected text — paste it with the middle mouse button.
</p>

<p align="center">
  <a href="README.md">Русская версия</a>
</p>

## Features

- Copies text automatically after a left-button selection.
- Pastes clipboard contents on a short middle-button click (`Ctrl+V`).
- Shows compact notifications above the cursor.
- Pauses automatic copying from the tray menu.
- Supports separate per-process exclusion lists for copying and pasting.
- Starts with Windows with administrator privileges; autostart is controlled from the tray.
- Leaves a selection untouched when it is made while holding left `Ctrl`.

## Install

Download the current installer from the [latest release page](https://github.com/Frommer-droid/Select-to-copy/releases/latest) and run it. The application supports Windows 10 and 11.

After installation, Select-to-Copy lives in the system tray:

- left-click the icon to open exclusion settings;
- choose `Pause` to temporarily stop automatic copying;
- choose `Resume` to restore normal behavior.

## Autostart

After installation, the application starts when the user signs in to Windows and runs with administrator privileges. It uses a Task Scheduler task, so no UAC prompt appears at sign-in. The `Start with Windows` item in the tray menu enables and disables autostart; the choice is stored in `settings.json` and is preserved across application updates.

If the application is started without administrator privileges, the `Start with Windows` item is unavailable: changing a Task Scheduler task requires elevated rights.

## Run from source

Python 3.12 or newer is required.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\pythonw.exe .\Select-to-Copy.pyw
```

`settings.json` and `select_to_copy.log` are created beside the application and are not tracked by Git.

## Build

The project builds with `Build_Tools/Select-to-Copy.spec` through `Build_Tools/SpecCompiler.pyw`. The resulting `Select-to-Copy/` directory contains the application, `VERSION`, `LICENSE`, and `RUNTIME_MANIFEST.json`.

Build an installer with:

```powershell
.\.venv\Scripts\python.exe .\00_CrRel_setup.py
```

The installer is created on the desktop.

## Version and license

Current source version: `1.14.2`. See [RELEASE_NOTES.md](RELEASE_NOTES.md) for the change history. This project is licensed under the [MIT License](LICENSE).
