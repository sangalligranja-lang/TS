"""نوار کناری ناوبری"""
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QButtonGroup, QFrame, QLabel, QPushButton, QVBoxLayout, QWidget
)


class Sidebar(QWidget):
    page_changed = Signal(int)

    NAV_ITEMS = [
        ("🏠   داشبورد",            0),
        ("👥   کاربران",            1),
        ("🔤   تحلیل متن",          2),
        ("☁️   ابر کلمات",          3),
        ("🔍   جستجو و فیلتر",     4),
    ]

    def __init__(self):
        super().__init__()
        self.setObjectName("sidebar")
        self.setFixedWidth(240)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        header = QLabel("ریتوییت")
        header.setObjectName("sidebarHeader")
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)

        subtitle = QLabel("تحلیلگر پیام‌های فارسی")
        subtitle.setObjectName("sidebarSubtitle")
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)

        self.group = QButtonGroup(self)
        self.group.setExclusive(True)

        self.buttons = []
        for label, idx in self.NAV_ITEMS:
            btn = QPushButton(label)
            btn.setObjectName("navButton")
            btn.setCheckable(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda _=False, i=idx: self.page_changed.emit(i))
            self.group.addButton(btn, idx)
            layout.addWidget(btn)
            self.buttons.append(btn)

        layout.addStretch()

        # پاورقی
        footer = QLabel("نسخه ۱.۰.۰\nبا ❤️ ساخته شده")
        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet("color: #6b7280; font-size: 10px; padding: 16px;")
        layout.addWidget(footer)

        self.set_current(0)

    def set_current(self, idx: int):
        for b in self.buttons:
            b.setChecked(self.group.id(b) == idx)

    def setEnabled(self, enabled: bool):
        for b in self.buttons:
            b.setEnabled(enabled)
