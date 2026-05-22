"""صفحه تحلیل محتوا: کلمات، منشن، هشتگ، URL و ایموجی"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QHeaderView, QLabel, QTableWidget, QTableWidgetItem,
    QTabWidget, QVBoxLayout, QWidget
)

from ..analyzer import AnalysisResult
from ..styles import COLORS
from .chart_widget import ChartCanvas


def _build_table(headers):
    t = QTableWidget()
    t.setColumnCount(len(headers))
    t.setHorizontalHeaderLabels(headers)
    t.setAlternatingRowColors(True)
    t.setSortingEnabled(True)
    t.setEditTriggers(QTableWidget.NoEditTriggers)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    t.verticalHeader().setVisible(False)
    return t


class TextView(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        title = QLabel("تحلیل محتوای متن")
        title.setObjectName("pageTitle")
        subtitle = QLabel("کلمات پرتکرار، منشن‌ها، هشتگ‌ها، لینک‌ها و ایموجی‌ها")
        subtitle.setObjectName("pageSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        self.tabs = QTabWidget()
        layout.addWidget(self.tabs, 1)

        self._make_tab_words()
        self._make_tab_mentions()
        self._make_tab_hashtags()
        self._make_tab_urls()
        self._make_tab_emojis()

    # ---------- ساخت تب‌ها ----------
    def _wrap(self, chart_title: str, headers, color: str):
        page = QWidget()
        v = QVBoxLayout(page)
        v.setContentsMargins(8, 8, 8, 8)
        v.setSpacing(12)

        chart_frame = QFrame()
        chart_frame.setObjectName("card")
        cv = QVBoxLayout(chart_frame)
        cv.setContentsMargins(16, 16, 16, 16)
        ttl = QLabel(chart_title)
        ttl.setStyleSheet(
            f"color: {COLORS['text']}; font-size: 14px; font-weight: bold;"
            " background: transparent;"
        )
        canvas = ChartCanvas(height=320)
        cv.addWidget(ttl)
        cv.addWidget(canvas)

        table_frame = QFrame()
        table_frame.setObjectName("card")
        tv = QVBoxLayout(table_frame)
        tv.setContentsMargins(16, 16, 16, 16)
        table = _build_table(headers)
        tv.addWidget(table)

        v.addWidget(chart_frame, 2)
        v.addWidget(table_frame, 3)
        return page, canvas, table

    def _make_tab_words(self):
        page, canvas, table = self._wrap(
            "۲۰ کلمه پرتکرار", ["کلمه", "تعداد"], COLORS["primary"]
        )
        self.tabs.addTab(page, "🔤  کلمات")
        self._words = (canvas, table)

    def _make_tab_mentions(self):
        page, canvas, table = self._wrap(
            "پرتکرارترین منشن‌ها", ["منشن", "تعداد"], COLORS["accent"]
        )
        self.tabs.addTab(page, "🏷️  منشن‌ها")
        self._mentions = (canvas, table)

    def _make_tab_hashtags(self):
        page, canvas, table = self._wrap(
            "پرتکرارترین هشتگ‌ها", ["هشتگ", "تعداد"], COLORS["pink"]
        )
        self.tabs.addTab(page, "#️⃣  هشتگ‌ها")
        self._hashtags = (canvas, table)

    def _make_tab_urls(self):
        page, canvas, table = self._wrap(
            "پربازدیدترین دامنه‌ها", ["دامنه / لینک", "تعداد"], COLORS["success"]
        )
        self.tabs.addTab(page, "🔗  لینک‌ها")
        self._urls = (canvas, table)

    def _make_tab_emojis(self):
        page, canvas, table = self._wrap(
            "ایموجی‌های پرتکرار", ["ایموجی", "تعداد"], COLORS["warning"]
        )
        self.tabs.addTab(page, "😊  ایموجی‌ها")
        self._emojis = (canvas, table)

    # ---------- پر کردن جدول ----------
    @staticmethod
    def _fill_table(table: QTableWidget, items):
        table.setSortingEnabled(False)
        table.setRowCount(len(items))
        for row, (k, v) in enumerate(items):
            it_k = QTableWidgetItem(str(k))
            it_v = QTableWidgetItem(str(v))
            it_v.setTextAlignment(Qt.AlignCenter)
            it_v.setData(Qt.UserRole, int(v))
            table.setItem(row, 0, it_k)
            table.setItem(row, 1, it_v)
        table.setSortingEnabled(True)

    def update_data(self, result: AnalysisResult):
        # کلمات
        self._words[0].plot_hbar(result.top_words(20),
                                 title="۲۰ کلمه پرتکرار",
                                 color=COLORS["primary"])
        self._fill_table(self._words[1], result.top_words(200))

        # منشن
        self._mentions[0].plot_hbar(result.top_mentions(15),
                                    title="پرتکرارترین منشن‌ها",
                                    color=COLORS["accent"])
        self._fill_table(self._mentions[1], result.top_mentions(200))

        # هشتگ
        self._hashtags[0].plot_hbar(result.top_hashtags(15),
                                    title="پرتکرارترین هشتگ‌ها",
                                    color=COLORS["pink"])
        self._fill_table(self._hashtags[1], result.top_hashtags(200))

        # دامنه
        self._urls[0].plot_hbar(result.top_domains(10),
                                title="۱۰ دامنه برتر",
                                color=COLORS["success"])
        # جدول URLها
        self._fill_table(self._urls[1], result.top_urls(200))

        # ایموجی
        self._emojis[0].plot_hbar(result.top_emojis(15),
                                  title="ایموجی‌های پرتکرار",
                                  color=COLORS["warning"])
        self._fill_table(self._emojis[1], result.top_emojis(200))
