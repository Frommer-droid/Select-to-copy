from __future__ import annotations

from PySide6.QtCore import (
    QEasingCurve,
    QParallelAnimationGroup,
    QPoint,
    QPointF,
    QPropertyAnimation,
    QRect,
    QRectF,
    QSize,
    Qt,
    QTimer,
    Slot,
)
from PySide6.QtGui import (
    QColor,
    QCursor,
    QFont,
    QFontMetrics,
    QGuiApplication,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
)
from PySide6.QtWidgets import QWidget

from app.config.app_config import (
    FEEDBACK_CURSOR_GAP,
    FEEDBACK_FADE_IN_MS,
    FEEDBACK_FADE_OUT_MS,
    FEEDBACK_HOLD_MS,
    FEEDBACK_SLIDE_PX,
)
from app.config.theme import BG_DARK, BG_LIGHT, FG_BRIGHT, GREEN, RED

SHADOW_MARGIN = 14
SHADOW_LAYERS = 10
SHADOW_SPREAD = 10
SHADOW_MAX_ALPHA = 34

ICON_SIZE = 20
PADDING_LEFT = 14
PADDING_RIGHT = 16
PADDING_Y = 9
ICON_TEXT_GAP = 9

TEXT_FONT_SIZE_PX = 14


def resolve_toast_position(cursor: QPoint, size: QSize, available: QRect) -> QPoint:
    """Размещает toast по центру над курсором, удерживая его на экране."""
    x = cursor.x() - size.width() // 2
    y = cursor.y() - size.height() - FEEDBACK_CURSOR_GAP

    if y < available.top():
        y = cursor.y() + FEEDBACK_CURSOR_GAP

    max_x = available.right() - size.width() + 1
    max_y = available.bottom() - size.height() + 1
    x = max(available.left(), min(x, max_x))
    y = max(available.top(), min(y, max_y))
    return QPoint(x, y)


class FeedbackToast(QWidget):
    """Ненавязчивое всплывающее подтверждение действия возле курсора."""

    def __init__(self) -> None:
        super().__init__(
            None,
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.WindowTransparentForInput
            | Qt.WindowType.WindowDoesNotAcceptFocus
            | Qt.WindowType.NoDropShadowWindowHint,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self._text = ""
        self._success = True
        self._animation: QParallelAnimationGroup | None = None
        self._font = QFont()
        self._font.setPixelSize(TEXT_FONT_SIZE_PX)
        self._font.setWeight(QFont.Weight.DemiBold)
        self._font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 0.2)
        self._font.setStyleStrategy(QFont.StyleStrategy.NoSubpixelAntialias)

        self._hold_timer = QTimer(self)
        self._hold_timer.setSingleShot(True)
        self._hold_timer.timeout.connect(self._start_hiding)

    def show_feedback(self, text: str, success: bool = True) -> None:
        self._text = text
        self._success = success
        self._rebuild_geometry()
        self._stop_animation()
        self._hold_timer.stop()
        target = self._resolve_position()

        if self.isVisible():
            self.setWindowOpacity(1.0)
            self.move(target)
            self.update()
            self._hold_timer.start(FEEDBACK_HOLD_MS)
            return

        self.setWindowOpacity(1.0 if FEEDBACK_FADE_IN_MS <= 0 else 0.0)
        self.move(target + QPoint(0, FEEDBACK_SLIDE_PX))
        self.show()
        self.raise_()
        self._start_showing(target)

    @Slot()
    def _on_showing_finished(self) -> None:
        self._hold_timer.start(FEEDBACK_HOLD_MS)

    @Slot()
    def _on_hiding_finished(self) -> None:
        self._animation = None
        self.hide()

    def hideEvent(self, event) -> None:  # noqa: N802
        self._hold_timer.stop()
        self._stop_animation()
        self.setWindowOpacity(1.0)
        super().hideEvent(event)

    def paintEvent(self, event) -> None:  # noqa: N802
        _ = event
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

        capsule = QRectF(self.rect()).adjusted(
            SHADOW_MARGIN, SHADOW_MARGIN, -SHADOW_MARGIN, -SHADOW_MARGIN
        )
        radius = capsule.height() / 2

        self._paint_shadow(painter, capsule, radius)
        self._paint_capsule(painter, capsule, radius)

        icon_rect = QRectF(
            capsule.left() + PADDING_LEFT,
            capsule.center().y() - ICON_SIZE / 2,
            ICON_SIZE,
            ICON_SIZE,
        )
        self._paint_icon(painter, icon_rect)

        text_rect = QRectF(
            icon_rect.right() + ICON_TEXT_GAP,
            capsule.top(),
            max(0.0, capsule.right() - icon_rect.right() - ICON_TEXT_GAP - PADDING_RIGHT),
            capsule.height(),
        )
        metrics = QFontMetrics(self._font)
        baseline = text_rect.center().y() + (metrics.ascent() - metrics.descent()) / 2
        text_path = QPainterPath()
        text_path.addText(QPointF(text_rect.left(), baseline), self._font, self._text)
        painter.fillPath(text_path, QColor(FG_BRIGHT))
        painter.end()

    @staticmethod
    def _paint_shadow(painter: QPainter, capsule: QRectF, radius: float) -> None:
        painter.setPen(Qt.PenStyle.NoPen)
        for layer in range(SHADOW_LAYERS, 0, -1):
            progress = layer / SHADOW_LAYERS
            alpha = max(1, int(SHADOW_MAX_ALPHA * (1.0 - progress) ** 2))
            spread = progress * SHADOW_SPREAD
            shadow = capsule.adjusted(-spread, -spread + 2.0, spread, spread + 2.0)
            painter.setBrush(QColor(0, 0, 0, alpha))
            painter.drawRoundedRect(shadow, radius + spread, radius + spread)

    @staticmethod
    def _paint_capsule(painter: QPainter, capsule: QRectF, radius: float) -> None:
        gradient = QLinearGradient(0.0, capsule.top(), 0.0, capsule.bottom())
        gradient.setColorAt(0.0, QColor(BG_LIGHT))
        gradient.setColorAt(1.0, QColor(BG_DARK))
        painter.setBrush(gradient)
        painter.setPen(QPen(QColor(255, 255, 255, 30), 1.0))
        painter.drawRoundedRect(capsule.adjusted(0.5, 0.5, -0.5, -0.5), radius, radius)

    def _paint_icon(self, painter: QPainter, icon_rect: QRectF) -> None:
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(GREEN if self._success else RED))
        painter.drawEllipse(icon_rect)

        pen = QPen(QColor(BG_DARK), 2.0)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        left = icon_rect.left()
        top = icon_rect.top()
        if self._success:
            path = QPainterPath()
            path.moveTo(left + 5.2, top + 10.3)
            path.lineTo(left + 8.5, top + 13.6)
            path.lineTo(left + 14.6, top + 6.6)
            painter.drawPath(path)
            return

        painter.drawLine(left + 7.0, top + 7.0, left + 13.0, top + 13.0)
        painter.drawLine(left + 13.0, top + 7.0, left + 7.0, top + 13.0)

    def _start_showing(self, target: QPoint) -> None:
        if FEEDBACK_FADE_IN_MS <= 0:
            self.setWindowOpacity(1.0)
            self.move(target)
            self._on_showing_finished()
            return

        fade = QPropertyAnimation(self, b"windowOpacity", self)
        fade.setDuration(FEEDBACK_FADE_IN_MS)
        fade.setStartValue(0.0)
        fade.setEndValue(1.0)
        fade.setEasingCurve(QEasingCurve.Type.OutCubic)

        group = QParallelAnimationGroup(self)
        group.addAnimation(fade)
        if FEEDBACK_SLIDE_PX > 0:
            slide = QPropertyAnimation(self, b"pos", self)
            slide.setDuration(FEEDBACK_FADE_IN_MS)
            slide.setStartValue(target + QPoint(0, FEEDBACK_SLIDE_PX))
            slide.setEndValue(target)
            slide.setEasingCurve(QEasingCurve.Type.OutCubic)
            group.addAnimation(slide)
        group.finished.connect(self._on_showing_finished)
        self._animation = group
        group.start()

    @Slot()
    def _start_hiding(self) -> None:
        self._stop_animation()
        if FEEDBACK_FADE_OUT_MS <= 0:
            self._on_hiding_finished()
            return
        fade = QPropertyAnimation(self, b"windowOpacity", self)
        fade.setDuration(FEEDBACK_FADE_OUT_MS)
        fade.setStartValue(self.windowOpacity())
        fade.setEndValue(0.0)
        fade.setEasingCurve(QEasingCurve.Type.InCubic)

        group = QParallelAnimationGroup(self)
        group.addAnimation(fade)
        group.finished.connect(self._on_hiding_finished)
        self._animation = group
        group.start()

    def _stop_animation(self) -> None:
        if self._animation is None:
            return
        self._animation.stop()
        self._animation.deleteLater()
        self._animation = None

    def _rebuild_geometry(self) -> None:
        metrics = QFontMetrics(self._font)
        text_width = metrics.horizontalAdvance(self._text)
        content_height = max(ICON_SIZE, metrics.height()) + 2 * PADDING_Y
        content_width = (
            PADDING_LEFT + ICON_SIZE + ICON_TEXT_GAP + text_width + PADDING_RIGHT
        )
        self.resize(
            content_width + 2 * SHADOW_MARGIN,
            content_height + 2 * SHADOW_MARGIN,
        )

    def _resolve_position(self) -> QPoint:
        cursor = QCursor.pos()
        screen = QGuiApplication.screenAt(cursor) or QGuiApplication.primaryScreen()
        if screen is None:
            return QPoint(
                cursor.x() - self.width() // 2,
                cursor.y() - self.height() - FEEDBACK_CURSOR_GAP,
            )
        return resolve_toast_position(cursor, self.size(), screen.availableGeometry())
