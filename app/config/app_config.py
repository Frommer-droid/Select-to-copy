from __future__ import annotations

import sys
from pathlib import Path

APP_ID = "mycompany.selecttocopy.utility.1.10"
APP_NAME = "Select-to-Copy"
LOG_FILE_NAME = "select_to_copy.log"
SETTINGS_FILE_NAME = "settings.json"
ICON_FILE_NAME = "logo.ico"
PAUSE_ICON_RELATIVE_PATH = "assets/icons/logo-pause.ico"
AUTOSTART_TASK_NAME = f"{APP_NAME} - elevated at logon"
DEFAULT_AUTOSTART_ENABLED = True

DRAG_THRESHOLD_PX = 10
COPY_SETTLE_DELAY_SEC = 0.05
CLIPBOARD_SETTLE_DELAY_SEC = 0.1
COPY_FEEDBACK_TEXT = "Скопировано"
PASTE_FEEDBACK_TEXT = "Вставлено"
FEEDBACK_HOLD_MS = 200
FEEDBACK_FADE_IN_MS = 0
FEEDBACK_FADE_OUT_MS = 0
FEEDBACK_SLIDE_PX = 0
FEEDBACK_CURSOR_GAP = 12
AUTO_PAUSE_POLL_INTERVAL_MS = 300


def _is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def project_root() -> Path:
    if _is_frozen():
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent.parent


def bundled_path(relative_path: str | Path) -> Path:
    if _is_frozen():
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            return Path(meipass) / relative_path
        return project_root() / relative_path
    return project_root() / relative_path
