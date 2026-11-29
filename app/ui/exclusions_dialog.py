from __future__ import annotations

from pathlib import Path
from typing import Callable

from PySide6.QtCore import Qt, Slot
from PySide6.QtWidgets import (
    QDialog,
    QPushButton,
    QSizePolicy,
    QStatusBar,
    QTabWidget,
    QVBoxLayout,
)

from app.config.theme import EXCLUSIONS_DIALOG_STYLESHEET
from app.models.exclusion_settings import ExclusionSettings
from app.ui.exclusions_tab import ExclusionsTabWidget

_COPY_CAPTION = "Процессы, в которых автокопирование должно выключаться:"
_PASTE_CAPTION = "Процессы, в которых вставка должна выключаться:"


class ExclusionsDialog(QDialog):
    def __init__(
        self,
        copy_exclusions: ExclusionSettings,
        paste_exclusions: ExclusionSettings,
        window_settings: dict[str, int | bool],
        captured_process_provider: Callable[[], str | None],
        copy_save_callback: Callable[[ExclusionSettings], None],
        paste_save_callback: Callable[[ExclusionSettings], None],
        copy_import_callback: Callable[[Path], ExclusionSettings],
        copy_export_callback: Callable[[Path, ExclusionSettings], None],
        paste_import_callback: Callable[[Path], ExclusionSettings],
        paste_export_callback: Callable[[Path, ExclusionSettings], None],
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Исключения")
        self.setModal(True)
        self.setStyleSheet(EXCLUSIONS_DIALOG_STYLESHEET)

        self._copy_save_callback = copy_save_callback
        self._paste_save_callback = paste_save_callback

        self._copy_tab = ExclusionsTabWidget(
            exclusions=copy_exclusions,
            caption=_COPY_CAPTION,
            captured_process_provider=captured_process_provider,
            import_callback=copy_import_callback,
            export_callback=copy_export_callback,
            parent=self,
        )
        self._paste_tab = ExclusionsTabWidget(
            exclusions=paste_exclusions,
            caption=_PASTE_CAPTION,
            captured_process_provider=captured_process_provider,
            import_callback=paste_import_callback,
            export_callback=paste_export_callback,
            parent=self,
        )

        self._tabs = QTabWidget(self)
        self._tabs.addTab(self._copy_tab, "Копирование")
        self._tabs.addTab(self._paste_tab, "Вставка (средняя кнопка)")

        self._save_button = QPushButton("Сохранить", self)
        self._save_button.setObjectName("primaryButton")
        self._save_button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self._save_button.clicked.connect(self._save_all_tabs)

        self._status_bar = QStatusBar(self)
        self._status_bar.setSizeGripEnabled(False)
        self._status_bar.setFixedHeight(22)
        self._status_bar.showMessage("Готово", 1200)

        self._copy_tab.status_message.connect(self._show_status)
        self._paste_tab.status_message.connect(self._show_status)

        root_layout = QVBoxLayout(self)
        root_layout.addWidget(self._tabs)
        root_layout.addWidget(self._save_button)
        root_layout.addWidget(self._status_bar)

        self._apply_window_settings(window_settings)

    def get_window_settings(self) -> dict[str, int | bool]:
        if self.isMaximized():
            geometry = self.normalGeometry()
        else:
            geometry = self.geometry()
        return {
            "x": geometry.x(),
            "y": geometry.y(),
            "width": geometry.width(),
            "height": geometry.height(),
            "maximized": self.isMaximized(),
        }

    @Slot()
    def _save_all_tabs(self) -> None:
        try:
            self._copy_save_callback(self._copy_tab.get_exclusion_settings())
            self._paste_save_callback(self._paste_tab.get_exclusion_settings())
        except Exception as error:
            self._show_status(f"Ошибка сохранения: {error}")
            return

        self._show_status("Сохранено")

    @Slot(str)
    def _show_status(self, message: str) -> None:
        self._status_bar.showMessage(message, 2200)

    def closeEvent(self, event) -> None:  # noqa: N802
        self._copy_tab.shutdown()
        self._paste_tab.shutdown()
        super().closeEvent(event)

    def reject(self) -> None:
        self._copy_tab.shutdown()
        self._paste_tab.shutdown()
        super().reject()

    def _apply_window_settings(self, window_settings: dict[str, int | bool]) -> None:
        width = int(window_settings.get("width", 540))
        height = int(window_settings.get("height", 420))
        x = int(window_settings.get("x", 120))
        y = int(window_settings.get("y", 120))
        maximized = bool(window_settings.get("maximized", False))

        self.resize(width, height)
        self.move(x, y)

        if maximized:
            self.setWindowState(self.windowState() | Qt.WindowState.WindowMaximized)