# Палитра One Dark Pro (hex, единый источник для всех стилей).
BG = "#282C34"
BG_DARK = "#21252B"
BG_LIGHT = "#2C313C"
BORDER = "#3E4451"
FG = "#ABB2BF"
FG_MUTED = "#5C6370"
FG_BRIGHT = "#FFFFFF"

BLUE = "#61AFEF"
BLUE_HOVER = "#7BBFF2"
BLUE_PRESSED = "#4FA0DC"

RED = "#E06C75"
RED_HOVER = "#E88A92"
RED_PRESSED = "#C95A63"

BUTTON_NEUTRAL = "#3E4451"
BUTTON_NEUTRAL_HOVER = "#4B5263"
BUTTON_NEUTRAL_PRESSED = "#2C313C"

# Цвета оверлея захвата и fallback-иконки трея.
OVERLAY_FILL = (40, 44, 52, 135)
OVERLAY_PANEL = (40, 44, 52, 232)
OVERLAY_BORDER = BLUE
OVERLAY_TEXT = FG
TRAY_FALLBACK_BG = BG
TRAY_PAUSE_DOT = RED

TRAY_MENU_STYLESHEET = f"""
QMenu {{
    background-color: {BG};
    color: {FG};
    border: 1px solid {BORDER};
}}
QMenu::item {{
    padding: 7px 24px 7px 16px;
}}
QMenu::item:selected {{
    background-color: {BLUE};
    color: {BG_DARK};
}}
QMenu::item:disabled {{
    color: {FG_MUTED};
    background-color: transparent;
}}
QMenu::separator {{
    height: 1px;
    background: {BORDER};
    margin: 4px 10px;
}}
"""

EXCLUSIONS_DIALOG_STYLESHEET = f"""
QDialog, QMessageBox, QFileDialog {{
    background-color: {BG};
    color: {FG};
}}
QLabel {{
    color: {FG};
}}
QLabel:disabled {{
    color: {FG_MUTED};
}}
QCheckBox {{
    color: {FG};
    spacing: 8px;
}}
QCheckBox:disabled {{
    color: {FG_MUTED};
}}
QCheckBox::indicator {{
    width: 16px;
    height: 16px;
    background-color: {BG_DARK};
    border: 1px solid {BORDER};
    border-radius: 3px;
}}
QCheckBox::indicator:hover {{
    border: 1px solid {BLUE};
}}
QCheckBox::indicator:checked {{
    background-color: {BLUE};
    border: 1px solid {BLUE};
}}
QCheckBox::indicator:checked:hover {{
    background-color: {BLUE_HOVER};
    border: 1px solid {BLUE_HOVER};
}}
QCheckBox::indicator:disabled {{
    background-color: {BG_LIGHT};
    border: 1px solid {BORDER};
}}
QListWidget, QLineEdit {{
    background-color: {BG_DARK};
    color: {FG};
    border: 1px solid {BORDER};
    border-radius: 4px;
    padding: 4px;
}}
QListWidget:focus, QLineEdit:focus {{
    border: 1px solid {BLUE};
}}
QLineEdit:disabled {{
    background-color: {BG_LIGHT};
    color: {FG_MUTED};
    border: 1px solid {BORDER};
}}
QLineEdit {{
    selection-background-color: {BLUE};
    selection-color: {BG_DARK};
}}
QListWidget {{
    outline: 0;
}}
QListWidget::item {{
    padding: 2px 4px;
    border: none;
}}
QListWidget::item:hover {{
    background-color: {BG_LIGHT};
    color: {FG_BRIGHT};
}}
QListWidget::item:selected {{
    background-color: {BLUE};
    color: {BG_DARK};
}}
QListWidget::item:selected:!active {{
    background-color: {BLUE};
    color: {BG_DARK};
}}
QListWidget:disabled {{
    background-color: {BG_LIGHT};
    color: {FG_MUTED};
    border: 1px solid {BORDER};
}}
QListView, QTreeView {{
    background-color: {BG_DARK};
    color: {FG};
    border: 1px solid {BORDER};
    border-radius: 4px;
    outline: 0;
}}
QListView::item:hover, QTreeView::item:hover {{
    background-color: {BG_LIGHT};
    color: {FG_BRIGHT};
}}
QListView::item:selected, QTreeView::item:selected {{
    background-color: {BLUE};
    color: {BG_DARK};
}}
QAbstractItemView {{
    selection-background-color: {BLUE};
    selection-color: {BG_DARK};
}}
QHeaderView::section {{
    background-color: {BG};
    color: {FG_MUTED};
    border: 1px solid {BORDER};
    padding: 4px;
}}
QComboBox {{
    background-color: {BG_DARK};
    color: {FG};
    border: 1px solid {BORDER};
    border-radius: 4px;
    padding: 4px 8px;
}}
QComboBox:hover, QComboBox:focus {{
    border: 1px solid {BLUE};
}}
QComboBox:disabled {{
    background-color: {BG_LIGHT};
    color: {FG_MUTED};
}}
QComboBox::drop-down {{
    border: none;
    width: 20px;
}}
QComboBox QAbstractItemView {{
    background-color: {BG_DARK};
    color: {FG};
    border: 1px solid {BORDER};
    selection-background-color: {BLUE};
    selection-color: {BG_DARK};
    outline: 0;
}}
QTabWidget::pane {{
    background-color: {BG};
    border: 1px solid {BORDER};
    border-radius: 4px;
    top: -1px;
}}
QTabBar::tab {{
    background-color: {BG_DARK};
    color: {FG_MUTED};
    border: 1px solid {BORDER};
    border-bottom: none;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
    padding: 6px 14px;
}}
QTabBar::tab:!selected:hover {{
    background-color: {BG_LIGHT};
    color: {FG};
}}
QTabBar::tab:selected {{
    background-color: {BG};
    color: {FG_BRIGHT};
}}
QTabBar::tab:disabled {{
    color: {FG_MUTED};
    background-color: {BG_DARK};
}}
QStatusBar {{
    background-color: {BG_DARK};
    color: {FG};
    border-top: 1px solid {BORDER};
    min-height: 20px;
    padding-left: 8px;
}}
QStatusBar::item {{
    border: none;
}}
QPushButton {{
    background-color: {BUTTON_NEUTRAL};
    color: {FG_BRIGHT};
    border: 1px solid {BUTTON_NEUTRAL};
    border-radius: 4px;
    padding: 5px 10px;
    font-weight: 600;
}}
QPushButton:hover {{
    background-color: {BUTTON_NEUTRAL_HOVER};
    border-color: {BUTTON_NEUTRAL_HOVER};
}}
QPushButton:pressed {{
    background-color: {BUTTON_NEUTRAL_PRESSED};
    border-color: {BUTTON_NEUTRAL_PRESSED};
}}
QPushButton:focus {{
    border: 1px solid {BLUE};
    outline: none;
}}
QPushButton:default {{
    border: 1px solid {BLUE};
}}
QPushButton:disabled {{
    background-color: {BG_LIGHT};
    color: {FG_MUTED};
    border-color: {BORDER};
}}
QToolButton {{
    background-color: {BUTTON_NEUTRAL};
    color: {FG_BRIGHT};
    border: 1px solid {BUTTON_NEUTRAL};
    border-radius: 4px;
    padding: 5px 10px;
}}
QToolButton:hover {{
    background-color: {BUTTON_NEUTRAL_HOVER};
    border-color: {BUTTON_NEUTRAL_HOVER};
}}
QToolButton:pressed {{
    background-color: {BUTTON_NEUTRAL_PRESSED};
    border-color: {BUTTON_NEUTRAL_PRESSED};
}}
QToolButton:disabled {{
    background-color: {BG_LIGHT};
    color: {FG_MUTED};
    border-color: {BORDER};
}}
QMessageBox QPushButton {{
    min-width: 70px;
}}
QScrollBar:vertical {{
    background-color: {BG_DARK};
    width: 12px;
    margin: 0px;
    border: none;
    border-left: 1px solid {BORDER};
}}
QScrollBar::handle:vertical {{
    background-color: {BORDER};
    min-height: 20px;
    border-radius: 6px;
    margin: 2px;
}}
QScrollBar::handle:vertical:hover {{
    background-color: {BUTTON_NEUTRAL_HOVER};
}}
QScrollBar::handle:vertical:pressed {{
    background-color: {BLUE};
}}
QScrollBar::sub-line:vertical {{
    height: 0px;
    background: none;
    border: none;
}}
QScrollBar::add-line:vertical {{
    height: 0px;
    background: none;
    border: none;
}}
QScrollBar::add-page:vertical {{
    background: none;
}}
QScrollBar::sub-page:vertical {{
    background: none;
}}
QScrollBar:horizontal {{
    background-color: {BG_DARK};
    height: 12px;
    margin: 0px;
    border: none;
    border-top: 1px solid {BORDER};
}}
QScrollBar::handle:horizontal {{
    background-color: {BORDER};
    min-width: 20px;
    border-radius: 6px;
    margin: 2px;
}}
QScrollBar::handle:horizontal:hover {{
    background-color: {BUTTON_NEUTRAL_HOVER};
}}
QScrollBar::handle:horizontal:pressed {{
    background-color: {BLUE};
}}
QScrollBar::sub-line:horizontal {{
    width: 0px;
    background: none;
    border: none;
}}
QScrollBar::add-line:horizontal {{
    width: 0px;
    background: none;
    border: none;
}}
QScrollBar::add-page:horizontal {{
    background: none;
}}
QScrollBar::sub-page:horizontal {{
    background: none;
}}
QPushButton#warningButton {{
    background-color: {RED};
    border-color: {RED};
    color: {FG_BRIGHT};
}}
QPushButton#warningButton:hover {{
    background-color: {RED_HOVER};
    border-color: {RED_HOVER};
}}
QPushButton#warningButton:pressed {{
    background-color: {RED_PRESSED};
    border-color: {RED_PRESSED};
}}
QPushButton#primaryButton {{
    background-color: {BLUE};
    color: {BG_DARK};
    border-color: {BLUE};
}}
QPushButton#primaryButton:hover {{
    background-color: {BLUE_HOVER};
    border-color: {BLUE_HOVER};
}}
QPushButton#primaryButton:pressed {{
    background-color: {BLUE_PRESSED};
    border-color: {BLUE_PRESSED};
}}
"""

TOOLTIP_STYLESHEET = f"""
QToolTip {{
    background-color: {BG_DARK};
    color: {FG};
    border: 1px solid {BLUE};
    padding: 2px 4px;
    font-size: 8px;
    font-weight: 500;
    border-radius: 2px;
}}
"""
