"""صفحه‌ی خوش‌آمدگویی - بارگذاری فایل JSON"""
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget
)

from ..styles import COLORS


class WelcomeView(QWidget):
    file_dropped = Signal(str)
    open_clicked = Signal()

    def __init__(self):
        super().__init__()
        self.setAcceptDrops(True)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(40, 40, 40, 40)
        outer.addStretch()

        # کارت مرکزی
        card = QFrame()
        card.setObjectName("card")
        card.setStyleSheet(
            f"QFrame#card {{ background-color: {COLORS['card']};"
            f" border: 2px dashed {COLORS['primary']}; border-radius: 18px; }}"
        )
        card.setMaximumWidth(720)
        card.setMinimumHeight(360)

        cl = QVBoxLayout(card)
        cl.setContentsMargins(40, 40, 40, 40)
        cl.setSpacing(14)
        cl.setAlignment(Qt.AlignCenter)

        icon = QLabel("📥")
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("font-size: 64px; background: transparent;")

        title = QLabel("به ریتوییت خوش آمدید")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(
            f"font-size: 26px; font-weight: bold; color: {COLORS['text']};"
            " background: transparent;"
        )

        subtitle = QLabel(
            "فایل JSON خود را اینجا رها کنید یا روی دکمه‌ی بازکردن بزنید"
        )
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet(
            f"color: {COLORS['text_muted']}; font-size: 14px; background: transparent;"
        )

        hint = QLabel(
            "ساختار پشتیبانی‌شده: لیستی از آبجکت‌ها با کلیدهای text و sender_id"
        )
        hint.setAlignment(Qt.AlignCenter)
        hint.setStyleSheet(
            f"color: {COLORS['text_muted']}; font-size: 11px; background: transparent;"
        )

        btn = QPushButton("📂  بازکردن فایل JSON")
        btn.setObjectName("primaryButton")
        btn.setMinimumHeight(46)
        btn.setMaximumWidth(260)
        btn.clicked.connect(self.open_clicked.emit)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_row.addWidget(btn)
        btn_row.addStretch()

        cl.addWidget(icon)
        cl.addWidget(title)
        cl.addWidget(subtitle)
        cl.addSpacing(10)
        cl.addLayout(btn_row)
        cl.addSpacing(10)
        cl.addWidget(hint)

        center = QHBoxLayout()
        center.addStretch()
        center.addWidget(card)
        center.addStretch()
        outer.addLayout(center)
        outer.addStretch()

    # --- پشتیبانی از کشیدن و رها کردن ---
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            path = url.toLocalFile()
            if path.lower().endswith((".json", ".ndjson", ".txt")):
                self.file_dropped.emit(path)
                return
