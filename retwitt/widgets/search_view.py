"""جستجو و فیلتر در پیام‌ها"""
from __future__ import annotations

from typing import List, Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox, QFrame, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget
)

from ..analyzer import AnalysisResult, Message
from ..styles import COLORS


class SearchView(QWidget):
    def __init__(self):
        super().__init__()
        self._result: Optional[AnalysisResult] = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        title = QLabel("جستجو و فیلتر")
        title.setObjectName("pageTitle")
        subtitle = QLabel("جستجو در محتوای پیام‌ها و فیلتر بر اساس کاربر")
        subtitle.setObjectName("pageSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        # کنترل‌ها
        controls_card = QFrame()
        controls_card.setObjectName("card")
        cc = QVBoxLayout(controls_card)
        cc.setContentsMargins(16, 16, 16, 16)
        cc.setSpacing(10)

        row = QHBoxLayout()
        row.setSpacing(10)

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("🔍  متن یا کلمه مورد جستجو...")
        self.search_box.returnPressed.connect(self._do_search)
        row.addWidget(self.search_box, 3)

        self.user_filter = QComboBox()
        self.user_filter.setMinimumWidth(220)
        self.user_filter.setEditable(False)
        row.addWidget(self.user_filter, 2)

        self.content_filter = QComboBox()
        self.content_filter.addItems([
            "همه پیام‌ها", "فقط دارای متن", "بدون متن",
            "شامل لینک", "شامل منشن", "شامل هشتگ", "شامل ایموجی",
        ])
        row.addWidget(self.content_filter, 2)

        self.btn = QPushButton("جستجو")
        self.btn.setObjectName("primaryButton")
        self.btn.clicked.connect(self._do_search)
        row.addWidget(self.btn, 1)

        cc.addLayout(row)

        self.status = QLabel("هنوز جستجویی انجام نشده.")
        self.status.setStyleSheet(
            f"color: {COLORS['text_muted']}; background: transparent;"
        )
        cc.addWidget(self.status)
        layout.addWidget(controls_card)

        # جدول
        table_card = QFrame()
        table_card.setObjectName("card")
        tcl = QVBoxLayout(table_card)
        tcl.setContentsMargins(16, 16, 16, 16)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(
            ["#", "شناسه کاربر", "طول", "متن پیام"]
        )
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setWordWrap(True)
        self.table.verticalHeader().setVisible(False)
        h = self.table.horizontalHeader()
        h.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        h.setSectionResizeMode(3, QHeaderView.Stretch)

        tcl.addWidget(self.table)
        layout.addWidget(table_card, 1)

    def update_data(self, result: AnalysisResult):
        self._result = result
        # پر کردن لیست کاربران
        self.user_filter.blockSignals(True)
        self.user_filter.clear()
        self.user_filter.addItem("همه کاربران")
        for sender, _ in result.sender_msg_counter.most_common():
            self.user_filter.addItem(sender)
        self.user_filter.blockSignals(False)
        self._do_search()

    def _do_search(self):
        if not self._result:
            return
        q = self.search_box.text().strip().lower()
        sel_user = self.user_filter.currentText()
        sel_filter = self.content_filter.currentText()

        msgs: List[Message] = []
        for m in self._result.messages:
            text = (m.text or "")
            tlow = text.lower()

            if sel_user and sel_user != "همه کاربران" and m.sender_id != sel_user:
                continue
            if sel_filter == "فقط دارای متن" and not m.has_text:
                continue
            if sel_filter == "بدون متن" and m.has_text:
                continue
            if sel_filter == "شامل لینک":
                if not any(k in tlow for k in ("http", "t.co", "www.")):
                    continue
            if sel_filter == "شامل منشن" and "@" not in text:
                continue
            if sel_filter == "شامل هشتگ" and "#" not in text:
                continue
            if sel_filter == "شامل ایموجی":
                from ..persian_utils import EMOJI_PATTERN
                if not EMOJI_PATTERN.search(text):
                    continue
            if q and q not in tlow:
                continue

            msgs.append(m)

        # محدودیت برای کارایی نمایش
        cap = 2000
        shown = msgs[:cap]
        self.status.setText(
            f"تعداد نتایج: {len(msgs):,} پیام"
            + (f" (نمایش {cap:,} مورد اول)" if len(msgs) > cap else "")
        )

        self.table.setRowCount(len(shown))
        for row, m in enumerate(shown):
            idx_item = QTableWidgetItem(str(m.index + 1))
            idx_item.setTextAlignment(Qt.AlignCenter)
            sender_item = QTableWidgetItem(m.sender_id)
            len_item = QTableWidgetItem(str(m.length))
            len_item.setTextAlignment(Qt.AlignCenter)
            text_item = QTableWidgetItem(m.text or "—")
            text_item.setToolTip(m.text or "")

            self.table.setItem(row, 0, idx_item)
            self.table.setItem(row, 1, sender_item)
            self.table.setItem(row, 2, len_item)
            self.table.setItem(row, 3, text_item)

        self.table.resizeRowsToContents()
