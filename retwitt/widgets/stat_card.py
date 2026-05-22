"""کارت آمار با گرادیانت زیبا"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout

from ..styles import gradient_qss


class StatCard(QFrame):
    """کارت نمایش یک عدد آماری با گرادیانت."""

    def __init__(self, title: str, value: str, subtitle: str = "",
                 gradient: tuple[str, str] = ("#8b5cf6", "#06b6d4"), icon: str = ""):
        super().__init__()
        self.setObjectName("statCard")
        self.setStyleSheet(gradient_qss(*gradient))
        self.setMinimumHeight(120)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(6)

        title_text = f"{icon}  {title}" if icon else title
        title_label = QLabel(title_text)
        title_label.setStyleSheet(
            "color: rgba(255,255,255,0.85);"
            " font-size: 12px; font-weight: bold; background: transparent;"
        )

        self.value_label = QLabel(value)
        self.value_label.setStyleSheet(
            "color: white; font-size: 30px; font-weight: bold; background: transparent;"
        )
        self.value_label.setTextInteractionFlags(Qt.TextSelectableByMouse)

        self.subtitle_label = QLabel(subtitle)
        self.subtitle_label.setStyleSheet(
            "color: rgba(255,255,255,0.75); font-size: 11px; background: transparent;"
        )
        self.subtitle_label.setVisible(bool(subtitle))

        layout.addWidget(title_label)
        layout.addWidget(self.value_label)
        layout.addWidget(self.subtitle_label)
        layout.addStretch()

    def update_value(self, value: str, subtitle: str = "") -> None:
        self.value_label.setText(value)
        if subtitle:
            self.subtitle_label.setText(subtitle)
            self.subtitle_label.setVisible(True)
