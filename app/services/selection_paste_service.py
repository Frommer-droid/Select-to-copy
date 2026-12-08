from __future__ import annotations

import logging
import time

from app.config.app_config import COPY_SETTLE_DELAY_SEC
from app.services.windows_scancode_input_service import send_left_ctrl_v

try:
    import win32gui

    PYWIN32_AVAILABLE = True
except ImportError:
    PYWIN32_AVAILABLE = False
    win32gui = None


class SelectionPasteService:
    def __init__(self, logger: logging.Logger) -> None:
        self._logger = logger
        if not PYWIN32_AVAILABLE:
            self._logger.warning(
                "pywin32 не установлена, вставка через среднюю кнопку мыши недоступна."
            )

    def paste_current_clipboard(self) -> bool:
        if not PYWIN32_AVAILABLE:
            return False

        try:
            hwnd = win32gui.GetForegroundWindow()
        except Exception as error:
            self._logger.exception("Ошибка получения foreground window: %s", error)
            return False
        if not hwnd:
            self._logger.debug("Не удалось получить foreground window.")
            return False

        try:
            win32gui.SetForegroundWindow(hwnd)
            time.sleep(COPY_SETTLE_DELAY_SEC)
        except Exception as error:
            self._logger.debug("Не удалось установить фокус на окно: %s", error)

        if not send_left_ctrl_v():
            self._logger.warning("SendInput не смог полностью отправить Ctrl+V.")
            return False

        self._logger.info("Выполнена вставка через Ctrl+V.")
        return True