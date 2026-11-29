from __future__ import annotations

import logging
import unittest

from app.services.mouse_selection_service import MouseSelectionService


class _StubSelectionService:
    @staticmethod
    def is_left_ctrl_pressed() -> bool:
        return False


class MouseSelectionServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        logger_name = f"test_mouse_{id(self)}"
        logger = logging.getLogger(logger_name)
        logger.handlers.clear()
        logger.propagate = False

        self._paste_slots: list[tuple[int, int]] = []
        self._service = MouseSelectionService(
            selection_service=_StubSelectionService(),
            should_process_drag=lambda: True,
            on_copy_requested=lambda _x, _y: None,
            should_process_paste=lambda: True,
            on_paste_requested=lambda x, y: self._paste_slots.append((x, y)),
            logger=logger,
        )

    def test_middle_click_triggers_paste_within_threshold(self) -> None:
        self._service._handle_middle_click(100, 100, pressed=True)
        self._service._handle_middle_click(103, 102, pressed=False)

        self.assertEqual([(103, 102)], self._paste_slots)

    def test_middle_movement_beyond_threshold_skips_paste(self) -> None:
        self._service._handle_middle_click(100, 100, pressed=True)
        self._service._handle_middle_click(200, 200, pressed=False)

        self.assertEqual([], self._paste_slots)

    def test_middle_click_ignored_when_left_drag_in_progress(self) -> None:
        self._service._handle_left_click(10, 10, pressed=True)
        self._service._handle_middle_click(100, 100, pressed=True)
        self._service._handle_middle_click(100, 100, pressed=False)

        self.assertEqual([], self._paste_slots)

    def test_middle_click_skipped_when_paste_disallowed(self) -> None:
        self._service._should_process_paste = lambda: False

        self._service._handle_middle_click(100, 100, pressed=True)
        self._service._handle_middle_click(100, 100, pressed=False)

        self.assertEqual([], self._paste_slots)

    def test_middle_release_without_press_does_nothing(self) -> None:
        self._service._handle_middle_click(100, 100, pressed=False)

        self.assertEqual([], self._paste_slots)

    def test_middle_state_resets_after_click(self) -> None:
        self._service._handle_middle_click(100, 100, pressed=True)
        self._service._handle_middle_click(101, 101, pressed=False)

        self._service._handle_middle_click(105, 105, pressed=False)

        self.assertEqual(1, len(self._paste_slots))


if __name__ == "__main__":
    unittest.main()