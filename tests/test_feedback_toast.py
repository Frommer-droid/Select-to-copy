from __future__ import annotations

import unittest

from PySide6.QtCore import QPoint, QRect, QSize

from app.config.app_config import FEEDBACK_CURSOR_GAP
from app.ui.feedback_toast import resolve_toast_position


class ToastPositionTests(unittest.TestCase):
    TOAST_SIZE = QSize(160, 60)
    SCREEN = QRect(0, 0, 1920, 1080)

    def test_places_toast_centered_above_cursor(self) -> None:
        cursor = QPoint(400, 300)

        position = resolve_toast_position(cursor, self.TOAST_SIZE, self.SCREEN)

        self.assertEqual(
            position,
            QPoint(
                400 - self.TOAST_SIZE.width() // 2,
                300 - self.TOAST_SIZE.height() - FEEDBACK_CURSOR_GAP,
            ),
        )

    def test_moves_toast_below_cursor_near_top_edge(self) -> None:
        cursor = QPoint(400, 10)

        position = resolve_toast_position(cursor, self.TOAST_SIZE, self.SCREEN)

        self.assertEqual(position.x(), 400 - self.TOAST_SIZE.width() // 2)
        self.assertEqual(position.y(), 10 + FEEDBACK_CURSOR_GAP)

    def test_keeps_toast_inside_right_edge(self) -> None:
        cursor = QPoint(1900, 300)

        position = resolve_toast_position(cursor, self.TOAST_SIZE, self.SCREEN)

        self.assertEqual(
            position.x(), self.SCREEN.right() - self.TOAST_SIZE.width() + 1
        )
        self.assertEqual(
            position.y(), 300 - self.TOAST_SIZE.height() - FEEDBACK_CURSOR_GAP
        )

    def test_keeps_toast_inside_left_edge(self) -> None:
        cursor = QPoint(20, 300)

        position = resolve_toast_position(cursor, self.TOAST_SIZE, self.SCREEN)

        self.assertEqual(position.x(), self.SCREEN.left())

    def test_keeps_toast_inside_small_screen(self) -> None:
        cursor = QPoint(110, 70)
        small_screen = QRect(0, 0, 120, 80)

        position = resolve_toast_position(cursor, self.TOAST_SIZE, small_screen)

        self.assertEqual(position, QPoint(0, 20))

    def test_keeps_toast_inside_screen_with_offset_origin(self) -> None:
        cursor = QPoint(-10, -10)
        second_screen = QRect(-1920, 0, 1920, 1080)

        position = resolve_toast_position(cursor, self.TOAST_SIZE, second_screen)

        self.assertGreaterEqual(position.x(), second_screen.left())
        self.assertGreaterEqual(position.y(), second_screen.top())
        self.assertLessEqual(
            position.x() + self.TOAST_SIZE.width() - 1, second_screen.right()
        )
        self.assertLessEqual(
            position.y() + self.TOAST_SIZE.height() - 1, second_screen.bottom()
        )


if __name__ == "__main__":
    unittest.main()
