from __future__ import annotations

from pathlib import Path
from typing import Callable

from PySide6.QtCore import QTimer, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.models.exclusion_settings import ExclusionSettings
from app.ui.process_capture_overlay import ProcessCaptureOverlay


class ExclusionsTabWidget(QWidget):
    _CAPTURE_START_DELAY_MS = 3000

    status_message = Signal(str)

    def __init__(
        self,
        exclusions: ExclusionSettings,
        caption: str,
        captured_process_provider: Callable[[], str | None],
        import_callback: Callable[[Path], ExclusionSettings],
        export_callback: Callable[[Path, ExclusionSettings], None],
        parent=None,
    ) -> None:
        super().__init__(parent)

        self._captured_process_provider = captured_process_provider
        self._import_callback = import_callback
        self._export_callback = export_callback
        self._capture_overlay: ProcessCaptureOverlay | None = None
        self._capture_start_timer = QTimer(self)
        self._capture_start_timer.setSingleShot(True)
        self._capture_start_timer.timeout.connect(self._show_capture_overlay)

        self._enabled_checkbox = QCheckBox("Включить исключения по процессам", self)
        self._enabled_checkbox.setChecked(exclusions.enabled)

        self._process_list = QListWidget(self)
        self._process_list.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self._populate_process_list(exclusions.process_names)

        self._process_input = QLineEdit(self)
        self._process_input.setPlaceholderText("process.exe")
        self._process_input.returnPressed.connect(self._add_process_from_input)

        self._add_process_button = QPushButton("Добавить", self)
        self._add_process_button.clicked.connect(self._add_process_from_input)

        self._remove_selected_button = QPushButton("Удалить выбранное", self)
        self._remove_selected_button.setObjectName("warningButton")
        self._remove_selected_button.clicked.connect(self._remove_selected_processes)

        self._capture_process_button = QPushButton("Захватить процесс...", self)
        self._capture_process_button.setObjectName("primaryButton")
        self._capture_process_button.clicked.connect(self._start_overlay_capture)

        self._import_button = QPushButton("Импорт", self)
        self._import_button.clicked.connect(self._import_from_file)

        self._export_button = QPushButton("Экспорт", self)
        self._export_button.clicked.connect(self._export_to_file)

        controls_layout = QHBoxLayout()
        controls_layout.addWidget(self._process_input, stretch=1)
        controls_layout.addWidget(self._add_process_button)

        actions_layout = QHBoxLayout()
        actions_layout.addWidget(self._remove_selected_button, 1)
        actions_layout.addWidget(self._capture_process_button, 1)

        import_export_layout = QHBoxLayout()
        import_export_layout.addWidget(self._import_button, 1)
        import_export_layout.addWidget(self._export_button, 1)

        root_layout = QVBoxLayout(self)
        root_layout.addWidget(self._enabled_checkbox)
        root_layout.addWidget(QLabel(caption, self))
        root_layout.addWidget(self._process_list, stretch=1)
        root_layout.addLayout(controls_layout)
        root_layout.addLayout(actions_layout)
        root_layout.addLayout(import_export_layout)

    def get_exclusion_settings(self) -> ExclusionSettings:
        return ExclusionSettings(
            enabled=self._enabled_checkbox.isChecked(),
            process_names=self._collect_process_names(),
        )

    def _add_process_from_input(self) -> None:
        process_name = self._process_input.text().strip()
        if self._add_process_name(process_name):
            self._process_input.clear()
            self.status_message.emit(f"Добавлено: {process_name}")
            return

        if process_name:
            self.status_message.emit(f"Уже в списке: {process_name}")

    def _remove_selected_processes(self) -> None:
        selected_items = self._process_list.selectedItems()
        if not selected_items:
            self.status_message.emit("Ничего не выбрано")
            return

        for item in selected_items:
            row = self._process_list.row(item)
            self._process_list.takeItem(row)
        self.status_message.emit(f"Удалено записей: {len(selected_items)}")

    def _start_overlay_capture(self) -> None:
        self._stop_capture_timer()
        self._cleanup_capture_overlay()

        user_choice = QMessageBox.information(
            self,
            "Захват процесса",
            (
                "Через 3 секунды появится полупрозрачный оверлей захвата.\n"
                "Сейчас активируйте нужное окно через панель задач.\n"
                "После появления оверлея кликните по нужному окну."
            ),
            QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Ok,
        )
        if user_choice != QMessageBox.StandardButton.Ok:
            return

        self._capture_start_timer.start(self._CAPTURE_START_DELAY_MS)
        self.status_message.emit("Захват активируется через 3 секунды...")

    def _show_capture_overlay(self) -> None:
        self._cleanup_capture_overlay()
        self._capture_overlay = ProcessCaptureOverlay(self)
        self._capture_overlay.capture_triggered.connect(self._schedule_finish_overlay_capture)
        self._capture_overlay.capture_canceled.connect(self._cancel_overlay_capture)
        self._capture_overlay.show_overlay()

    def _schedule_finish_overlay_capture(self) -> None:
        QTimer.singleShot(120, self._finish_overlay_capture)

    def _finish_overlay_capture(self) -> None:
        process_name = self._captured_process_provider()
        self._cleanup_capture_overlay()
        self._restore_dialog_after_capture()

        if not process_name:
            self.status_message.emit(
                "Не удалось определить процесс выбранного окна. Повторите захват."
            )
            return

        added = self._add_process_name(process_name)
        if added:
            self.status_message.emit(f"Процесс добавлен: {process_name}")
            return

        self.status_message.emit(f"Уже в списке: {process_name}")

    def _cancel_overlay_capture(self) -> None:
        self._cleanup_capture_overlay()
        self._restore_dialog_after_capture()
        self.status_message.emit("Захват отменен")

    def _restore_dialog_after_capture(self) -> None:
        window = self.window()
        if window is not None:
            window.raise_()
            window.activateWindow()

    def _cleanup_capture_overlay(self) -> None:
        if self._capture_overlay is None:
            return
        try:
            self._capture_overlay.capture_triggered.disconnect(self._schedule_finish_overlay_capture)
        except Exception:
            pass
        try:
            self._capture_overlay.capture_canceled.disconnect(self._cancel_overlay_capture)
        except Exception:
            pass
        self._capture_overlay.deleteLater()
        self._capture_overlay = None

    def _stop_capture_timer(self) -> None:
        if self._capture_start_timer.isActive():
            self._capture_start_timer.stop()

    def _import_from_file(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Импорт исключений",
            str(Path.home()),
            "JSON files (*.json);;All files (*.*)",
        )
        if not file_path:
            return

        try:
            exclusions = self._import_callback(Path(file_path))
        except Exception as error:
            self.status_message.emit(f"Ошибка импорта: {error}")
            return

        self._enabled_checkbox.setChecked(exclusions.enabled)
        self._populate_process_list(exclusions.process_names)
        self.status_message.emit("Исключения импортированы")

    def _export_to_file(self) -> None:
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Экспорт исключений",
            str(Path.home() / "select_to_copy_exclusions.json"),
            "JSON files (*.json);;All files (*.*)",
        )
        if not file_path:
            return

        exclusions = self.get_exclusion_settings()
        try:
            self._export_callback(Path(file_path), exclusions)
        except Exception as error:
            self.status_message.emit(f"Ошибка экспорта: {error}")
            return

        self.status_message.emit("Исключения экспортированы")

    def _add_process_name(self, process_name: str) -> bool:
        process_name = process_name.strip()
        if not process_name:
            return False

        normalized_process_name = process_name.lower()
        existing_process_names = {name.lower() for name in self._collect_process_names()}
        if normalized_process_name in existing_process_names:
            return False

        self._process_list.addItem(QListWidgetItem(process_name))
        return True

    def _collect_process_names(self) -> list[str]:
        process_names: list[str] = []
        for index in range(self._process_list.count()):
            item = self._process_list.item(index)
            process_name = item.text().strip()
            if process_name:
                process_names.append(process_name)
        return process_names

    def _populate_process_list(self, process_names: list[str]) -> None:
        self._process_list.clear()
        for process_name in process_names:
            self._add_process_name(process_name)

    def closeEvent(self, event) -> None:  # noqa: N802
        self.shutdown()
        super().closeEvent(event)

    def reject(self) -> None:
        self.shutdown()
        super().reject()

    def shutdown(self) -> None:
        self._stop_capture_timer()
        self._cleanup_capture_overlay()