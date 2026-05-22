"""تم تاریک حرفه‌ای، فونت‌های فارسی و QSS"""
from __future__ import annotations

import os
import urllib.request
from pathlib import Path
from typing import Optional

from PySide6.QtGui import QFontDatabase

# ----- پالت رنگ نئون/گرادیانت -------------------------------------------
COLORS = {
    "bg":            "#0a0e1a",
    "bg_alt":        "#0f1424",
    "sidebar":       "#11172a",
    "card":          "#161d33",
    "card_alt":      "#1a2342",
    "border":        "#262f4f",
    "text":          "#f1f5f9",
    "text_muted":    "#94a3b8",
    "primary":       "#8b5cf6",   # بنفش
    "primary_dark":  "#6d28d9",
    "accent":        "#06b6d4",   # سایان
    "pink":          "#ec4899",
    "success":       "#10b981",
    "warning":       "#f59e0b",
    "danger":        "#ef4444",
    "yellow":        "#eab308",
    "blue":          "#3b82f6",
}

CARD_GRADIENTS = [
    ("#8b5cf6", "#06b6d4"),   # بنفش → سایان
    ("#ec4899", "#8b5cf6"),   # صورتی → بنفش
    ("#06b6d4", "#10b981"),   # سایان → سبز
    ("#f59e0b", "#ef4444"),   # نارنجی → قرمز
    ("#3b82f6", "#06b6d4"),   # آبی → سایان
    ("#eab308", "#f59e0b"),   # زرد → نارنجی
]


# ----- بارگذاری فونت فارسی ----------------------------------------------

_FONT_URL = (
    "https://github.com/rastikerdar/vazirmatn/releases/download/"
    "v33.003/Vazirmatn-Regular.ttf"
)


def _resources_dir() -> Path:
    p = Path(__file__).resolve().parent / "resources"
    p.mkdir(parents=True, exist_ok=True)
    return p


def load_persian_font() -> Optional[str]:
    """فونت Vazirmatn را بارگذاری می‌کند. اگر نبود تلاش می‌کند دانلود کند."""
    fonts_dir = _resources_dir() / "fonts"
    fonts_dir.mkdir(parents=True, exist_ok=True)
    font_path = fonts_dir / "Vazirmatn-Regular.ttf"

    if not font_path.exists():
        try:
            urllib.request.urlretrieve(_FONT_URL, font_path)
        except Exception:
            # اگر دانلود ممکن نبود، روی فونت پیش‌فرض سیستم می‌افتیم
            pass

    if font_path.exists():
        font_id = QFontDatabase.addApplicationFont(str(font_path))
        if font_id != -1:
            families = QFontDatabase.applicationFontFamilies(font_id)
            if families:
                return families[0]

    # fallback: تلاش روی فونت‌های ویندوزی فارسی
    for fam in ("Vazirmatn", "Vazir", "IRANSans", "Tahoma", "Segoe UI"):
        if fam in QFontDatabase.families():
            return fam
    return None


# ----- استایل اصلی برنامه ------------------------------------------------

APP_STYLESHEET = f"""
/* ----- پنجره و پس‌زمینه ----- */
QMainWindow, QDialog {{
    background-color: {COLORS['bg']};
    color: {COLORS['text']};
}}
QWidget {{
    color: {COLORS['text']};
    font-size: 13px;
}}

/* ----- نوار کناری ----- */
#sidebar {{
    background-color: {COLORS['sidebar']};
    border-left: 1px solid {COLORS['border']};
}}
#sidebarHeader {{
    color: {COLORS['text']};
    font-size: 22px;
    font-weight: bold;
    padding: 16px 20px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {COLORS['primary']}, stop:1 {COLORS['accent']});
    color: white;
    border-radius: 12px;
    margin: 12px;
}}
#sidebarSubtitle {{
    color: {COLORS['text_muted']};
    font-size: 11px;
    padding: 0 16px 12px 16px;
}}
QPushButton#navButton {{
    background-color: transparent;
    color: {COLORS['text_muted']};
    border: none;
    padding: 12px 18px;
    text-align: right;
    font-size: 14px;
    border-radius: 10px;
    margin: 2px 10px;
}}
QPushButton#navButton:hover {{
    background-color: {COLORS['card']};
    color: {COLORS['text']};
}}
QPushButton#navButton:checked {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(139,92,246,0.18), stop:1 rgba(6,182,212,0.18));
    color: {COLORS['text']};
    border-right: 3px solid {COLORS['primary']};
    font-weight: bold;
}}

/* ----- محتوای اصلی ----- */
#contentArea {{
    background-color: {COLORS['bg']};
}}
#pageTitle {{
    color: {COLORS['text']};
    font-size: 24px;
    font-weight: bold;
    padding: 8px 0;
}}
#pageSubtitle {{
    color: {COLORS['text_muted']};
    font-size: 13px;
    padding-bottom: 16px;
}}

/* ----- دکمه‌ها ----- */
QPushButton {{
    background-color: {COLORS['card']};
    color: {COLORS['text']};
    border: 1px solid {COLORS['border']};
    padding: 9px 18px;
    border-radius: 8px;
    font-size: 13px;
}}
QPushButton:hover {{
    background-color: {COLORS['card_alt']};
    border-color: {COLORS['primary']};
}}
QPushButton:pressed {{
    background-color: {COLORS['primary_dark']};
}}
QPushButton#primaryButton {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {COLORS['primary']}, stop:1 {COLORS['accent']});
    color: white;
    border: none;
    font-weight: bold;
    padding: 12px 24px;
    border-radius: 10px;
    font-size: 14px;
}}
QPushButton#primaryButton:hover {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {COLORS['accent']}, stop:1 {COLORS['primary']});
}}
QPushButton#primaryButton:disabled {{
    background: {COLORS['border']};
    color: {COLORS['text_muted']};
}}

/* ----- ورودی‌ها ----- */
QLineEdit, QTextEdit, QSpinBox, QComboBox {{
    background-color: {COLORS['card']};
    color: {COLORS['text']};
    border: 1px solid {COLORS['border']};
    padding: 9px 12px;
    border-radius: 8px;
    selection-background-color: {COLORS['primary']};
}}
QLineEdit:focus, QTextEdit:focus, QSpinBox:focus, QComboBox:focus {{
    border-color: {COLORS['primary']};
}}
QComboBox::drop-down {{ border: none; width: 22px; }}
QComboBox QAbstractItemView {{
    background-color: {COLORS['card']};
    color: {COLORS['text']};
    selection-background-color: {COLORS['primary']};
    border: 1px solid {COLORS['border']};
    outline: 0;
}}

/* ----- جدول ----- */
QTableWidget, QTableView, QTreeWidget, QListWidget {{
    background-color: {COLORS['card']};
    alternate-background-color: {COLORS['card_alt']};
    color: {COLORS['text']};
    border: 1px solid {COLORS['border']};
    border-radius: 10px;
    gridline-color: {COLORS['border']};
    selection-background-color: rgba(139,92,246,0.35);
    selection-color: {COLORS['text']};
}}
QTableWidget::item, QTableView::item {{
    padding: 8px;
    border: none;
}}
QHeaderView::section {{
    background-color: {COLORS['card_alt']};
    color: {COLORS['text']};
    padding: 10px;
    border: none;
    border-bottom: 2px solid {COLORS['primary']};
    font-weight: bold;
}}
QHeaderView {{ background-color: transparent; }}
QTableCornerButton::section {{
    background-color: {COLORS['card_alt']};
    border: none;
}}

/* ----- اسکرول ----- */
QScrollBar:vertical {{
    background: transparent;
    width: 10px;
    margin: 4px;
}}
QScrollBar::handle:vertical {{
    background: {COLORS['border']};
    min-height: 30px;
    border-radius: 5px;
}}
QScrollBar::handle:vertical:hover {{
    background: {COLORS['primary']};
}}
QScrollBar:horizontal {{
    background: transparent;
    height: 10px;
    margin: 4px;
}}
QScrollBar::handle:horizontal {{
    background: {COLORS['border']};
    min-width: 30px;
    border-radius: 5px;
}}
QScrollBar::handle:horizontal:hover {{ background: {COLORS['primary']}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ background: none; border: none; }}

/* ----- کارت ----- */
QFrame#card {{
    background-color: {COLORS['card']};
    border: 1px solid {COLORS['border']};
    border-radius: 14px;
}}
QLabel#cardTitle {{
    color: {COLORS['text_muted']};
    font-size: 12px;
    font-weight: bold;
}}
QLabel#cardValue {{
    color: {COLORS['text']};
    font-size: 28px;
    font-weight: bold;
}}
QLabel#cardSubtitle {{
    color: {COLORS['text_muted']};
    font-size: 11px;
}}

/* ----- منو و نوار وضعیت ----- */
QMenuBar {{ background-color: {COLORS['sidebar']}; color: {COLORS['text']}; }}
QMenuBar::item:selected {{ background: {COLORS['card']}; }}
QMenu {{
    background-color: {COLORS['card']};
    color: {COLORS['text']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
}}
QMenu::item:selected {{ background: {COLORS['primary']}; color: white; }}
QStatusBar {{
    background-color: {COLORS['sidebar']};
    color: {COLORS['text_muted']};
    border-top: 1px solid {COLORS['border']};
}}

/* ----- پراگرس ----- */
QProgressBar {{
    background-color: {COLORS['card']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    text-align: center;
    color: {COLORS['text']};
    height: 18px;
}}
QProgressBar::chunk {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {COLORS['primary']}, stop:1 {COLORS['accent']});
    border-radius: 5px;
}}

/* ----- تب ----- */
QTabWidget::pane {{
    border: 1px solid {COLORS['border']};
    border-radius: 10px;
    background: {COLORS['card']};
    top: -1px;
}}
QTabBar::tab {{
    background: transparent;
    color: {COLORS['text_muted']};
    padding: 10px 22px;
    border: 1px solid transparent;
    border-bottom: none;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    margin-left: 2px;
}}
QTabBar::tab:selected {{
    background: {COLORS['card']};
    color: {COLORS['text']};
    border-color: {COLORS['border']};
    border-bottom: 2px solid {COLORS['primary']};
}}
QTabBar::tab:hover:!selected {{ color: {COLORS['text']}; }}

/* ----- توضیحات ----- */
QToolTip {{
    background-color: {COLORS['card_alt']};
    color: {COLORS['text']};
    border: 1px solid {COLORS['primary']};
    padding: 6px;
    border-radius: 6px;
}}
"""


def gradient_qss(c1: str, c2: str) -> str:
    """QSS گرادیانت دلخواه برای کارت‌های آماری."""
    return (
        f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1,"
        f" stop:0 {c1}, stop:1 {c2});"
        " border-radius: 14px; border: none;"
    )
