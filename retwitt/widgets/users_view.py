"""صفحه تحلیل کاربران: فعال‌ترین‌ها، طولانی‌ترین پیام‌ها"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QHeaderView, QLabel, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QWidget
)

from ..analyzer import AnalysisResult
from ..styles import COLORS
from .chart_widget import ChartCanvas


class UsersView(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        title = QLabel("تحلیل کاربران")
        title.setObjectName("pageTitle")
        subtitle = QLabel("فعال‌ترین فرستندگان و سهم آن‌ها از پیام‌ها")
        subtitle.setObjectName("pageSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        # ردیف نمودارها
        charts = QHBoxLayout()
        charts.setSpacing(14)
        self.chart_msgs = self._chart_card("تعداد پیام هر کاربر")
        self.chart_words = self._chart_card("تعداد کلمات هر کاربر")
        charts.addWidget(self.chart_msgs[0])
        charts.addWidget(self.chart_words[0])
        layout.addLayout(charts)

        # جدول کاربران
        table_card = QFrame()
        table_card.setObjectName("card")
        tcl = QVBoxLayout(table_card)
        tcl.setContentsMargins(16, 16, 16, 16)
        tcl.setSpacing(8)

        hdr = QLabel("جدول کامل کاربران")
        hdr.setStyleSheet(
            f"color: {COLORS['text']}; font-size: 14px; font-weight: bold;"
            " background: transparent;"
        )
        tcl.addWidget(hdr)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(
            ["شناسه کاربر (sender_id)", "تعداد پیام", "کل کلمات",
             "کل کاراکتر", "میانگین طول"]
        )
        self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(True)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        tcl.addWidget(self.table)
        layout.addWidget(table_card, 1)

    def _chart_card(self, title: str):
        frame = QFrame()
        frame.setObjectName("card")
        v = QVBoxLayout(frame)
        v.setContentsMargins(16, 16, 16, 16)
        v.setSpacing(8)
        lbl = QLabel(title)
        lbl.setStyleSheet(
            f"color: {COLORS['text']}; font-size: 14px; font-weight: bold;"
            " background: transparent;"
        )
        canvas = ChartCanvas(height=300)
        v.addWidget(lbl)
        v.addWidget(canvas)
        return frame, canvas

    def update_data(self, result: AnalysisResult):
        self.chart_msgs[1].plot_hbar(
            result.top_users(10),
            title="۱۰ کاربر برتر بر اساس تعداد پیام",
            color=COLORS["primary"],
        )
        self.chart_words[1].plot_hbar(
            result.sender_word_counter.most_common(10),
            title="۱۰ کاربر برتر بر اساس کل کلمات",
            color=COLORS["accent"],
        )

        # جدول
        self.table.setSortingEnabled(False)
        users = result.sender_msg_counter.most_common()
        self.table.setRowCount(len(users))
        for row, (sender, count) in enumerate(users):
            words = result.sender_word_counter.get(sender, 0)
            chars = result.sender_char_counter.get(sender, 0)
            avg = (chars / count) if count else 0
            for col, val in enumerate([sender, count, words, chars, f"{avg:.1f}"]):
                item = QTableWidgetItem(str(val))
                if col >= 1:
                    item.setTextAlignment(Qt.AlignCenter)
                # مقدار عددی برای مرتب‌سازی صحیح
                if col in (1, 2, 3):
                    item.setData(Qt.UserRole, int(val))
                self.table.setItem(row, col, item)
        self.table.setSortingEnabled(True)
