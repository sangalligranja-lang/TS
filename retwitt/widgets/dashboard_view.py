"""داشبورد کلی - کارت‌های آماری + نمودارهای خلاصه"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame, QGridLayout, QHBoxLayout, QLabel, QScrollArea, QVBoxLayout, QWidget
)

from ..analyzer import AnalysisResult
from ..styles import CARD_GRADIENTS, COLORS
from .chart_widget import ChartCanvas
from .stat_card import StatCard


def _fmt(n: int) -> str:
    return f"{n:,}".replace(",", "،")


def _percent(part: int, total: int) -> str:
    if total == 0:
        return "۰٪"
    return f"{(part / total * 100):.1f}٪"


class DashboardView(QWidget):
    def __init__(self):
        super().__init__()
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        container = QWidget()
        scroll.setWidget(container)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

        self._layout = QVBoxLayout(container)
        self._layout.setContentsMargins(20, 20, 20, 20)
        self._layout.setSpacing(18)

        # عنوان صفحه
        title = QLabel("داشبورد")
        title.setObjectName("pageTitle")
        subtitle = QLabel("نمای کلی از پیام‌ها و کاربران")
        subtitle.setObjectName("pageSubtitle")
        self._layout.addWidget(title)
        self._layout.addWidget(subtitle)

        # شبکه کارت‌ها
        self.cards_grid = QGridLayout()
        self.cards_grid.setSpacing(14)
        self._layout.addLayout(self.cards_grid)

        # نمودارها
        charts_row = QHBoxLayout()
        charts_row.setSpacing(14)

        self.chart_users = self._wrap_chart(
            "فعال‌ترین کاربران", height=360
        )
        self.chart_words = self._wrap_chart(
            "پرتکرارترین کلمات", height=360
        )
        charts_row.addWidget(self.chart_users[0])
        charts_row.addWidget(self.chart_words[0])
        self._layout.addLayout(charts_row)

        # ردیف دوم نمودار
        charts_row2 = QHBoxLayout()
        charts_row2.setSpacing(14)
        self.chart_dist = self._wrap_chart("توزیع طول پیام‌ها", height=300)
        self.chart_pie = self._wrap_chart("ترکیب محتوای پیام‌ها", height=300)
        charts_row2.addWidget(self.chart_dist[0])
        charts_row2.addWidget(self.chart_pie[0])
        self._layout.addLayout(charts_row2)

        self._layout.addStretch()

        # ساخت کارت‌های اولیه با مقادیر صفر
        self._cards: dict[str, StatCard] = {}
        defs = [
            ("کل پیام‌ها", "📨"),
            ("پیام‌های متن‌دار", "📝"),
            ("کاربران یکتا", "👥"),
            ("میانگین طول", "📏"),
            ("منشن‌ها", "🏷️"),
            ("هشتگ‌ها", "#️⃣"),
            ("لینک‌ها", "🔗"),
            ("ایموجی‌ها", "😊"),
        ]
        for i, (name, icon) in enumerate(defs):
            grad = CARD_GRADIENTS[i % len(CARD_GRADIENTS)]
            card = StatCard(name, "۰", "—", grad, icon)
            self._cards[name] = card
            self.cards_grid.addWidget(card, i // 4, i % 4)

    def _wrap_chart(self, title: str, height: int = 320):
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
        canvas = ChartCanvas(height=height)
        v.addWidget(lbl)
        v.addWidget(canvas)
        return frame, canvas

    # ----- API -----

    def update_data(self, result: AnalysisResult) -> None:
        # کارت‌ها
        self._cards["کل پیام‌ها"].update_value(
            _fmt(result.total_messages),
            f"شامل {_fmt(result.empty_messages)} پیام بدون متن",
        )
        self._cards["پیام‌های متن‌دار"].update_value(
            _fmt(result.text_messages),
            _percent(result.text_messages, result.total_messages),
        )
        self._cards["کاربران یکتا"].update_value(
            _fmt(result.unique_senders),
            f"در میان {_fmt(result.total_messages)} پیام",
        )
        self._cards["میانگین طول"].update_value(
            f"{result.avg_length:.0f}",
            f"میانگین {result.avg_words:.1f} کلمه در پیام",
        )
        self._cards["منشن‌ها"].update_value(
            _fmt(sum(result.mention_counter.values())),
            f"در {_fmt(result.contains_mention)} پیام",
        )
        self._cards["هشتگ‌ها"].update_value(
            _fmt(sum(result.hashtag_counter.values())),
            f"در {_fmt(result.contains_hashtag)} پیام",
        )
        self._cards["لینک‌ها"].update_value(
            _fmt(sum(result.url_counter.values())),
            f"در {_fmt(result.contains_url)} پیام",
        )
        self._cards["ایموجی‌ها"].update_value(
            _fmt(sum(result.emoji_counter.values())),
            f"در {_fmt(result.contains_emoji)} پیام",
        )

        # نمودارها
        self.chart_users[1].plot_hbar(
            result.top_users(10), title="۱۰ کاربر برتر",
            color=COLORS["primary"],
        )
        self.chart_words[1].plot_hbar(
            result.top_words(15), title="۱۵ کلمه پرتکرار",
            color=COLORS["accent"],
        )
        self.chart_dist[1].plot_vbar(
            result.length_distribution(), title="توزیع طول پیام (کاراکتر)",
            color=COLORS["pink"],
        )
        self.chart_pie[1].plot_pie(
            [
                ("متن خالی", result.empty_messages),
                ("شامل لینک", result.contains_url),
                ("شامل منشن", result.contains_mention),
                ("شامل هشتگ", result.contains_hashtag),
                ("شامل ایموجی", result.contains_emoji),
            ],
            title="ترکیب محتوا",
        )
