"""ویجت نمودار با matplotlib متناسب با تم تاریک"""
from __future__ import annotations

from typing import List, Sequence, Tuple

import matplotlib
matplotlib.use("QtAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from PySide6.QtWidgets import QVBoxLayout, QWidget

from ..styles import COLORS

# تنظیمات سراسری برای ظاهر تاریک نمودارها
plt.rcParams.update({
    "figure.facecolor": COLORS["card"],
    "axes.facecolor":   COLORS["card"],
    "axes.edgecolor":   COLORS["border"],
    "axes.labelcolor":  COLORS["text"],
    "axes.titlecolor":  COLORS["text"],
    "xtick.color":      COLORS["text_muted"],
    "ytick.color":      COLORS["text_muted"],
    "grid.color":       COLORS["border"],
    "text.color":       COLORS["text"],
    "savefig.facecolor": COLORS["card"],
})


def _persian(text: str) -> str:
    """شکل صحیح متن فارسی برای matplotlib."""
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text


class ChartCanvas(QWidget):
    """ظرف کلی برای نمایش یک نمودار matplotlib."""

    def __init__(self, parent=None, height: int = 320):
        super().__init__(parent)
        self.figure = Figure(figsize=(6, height / 90), tight_layout=True)
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.canvas)
        self.setMinimumHeight(height)

    def clear(self):
        self.figure.clear()
        self.canvas.draw()

    # ---------- نمودار میله‌ای افقی ----------
    def plot_hbar(self, items: Sequence[Tuple[str, int]], title: str = "",
                  color: str = COLORS["primary"]):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        if not items:
            ax.text(0.5, 0.5, _persian("داده‌ای موجود نیست"),
                    ha="center", va="center", color=COLORS["text_muted"])
            ax.set_axis_off()
            self.canvas.draw()
            return
        labels = [_persian(str(k)) for k, _ in items][::-1]
        values = [v for _, v in items][::-1]
        bars = ax.barh(labels, values, color=color, edgecolor="none")
        for bar, val in zip(bars, values):
            ax.text(bar.get_width() * 1.01, bar.get_y() + bar.get_height() / 2,
                    f" {val}", va="center", fontsize=9, color=COLORS["text"])
        ax.set_title(_persian(title), fontsize=12, pad=12)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.tick_params(axis="x", labelsize=9)
        ax.tick_params(axis="y", labelsize=10)
        ax.grid(axis="x", linestyle="--", alpha=0.3)
        self.canvas.draw()

    # ---------- نمودار میله‌ای عمودی ----------
    def plot_vbar(self, items: Sequence[Tuple[str, int]], title: str = "",
                  color: str = COLORS["accent"]):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        if not items:
            ax.text(0.5, 0.5, _persian("داده‌ای موجود نیست"),
                    ha="center", va="center", color=COLORS["text_muted"])
            ax.set_axis_off()
            self.canvas.draw()
            return
        labels = [_persian(str(k)) for k, _ in items]
        values = [v for _, v in items]
        bars = ax.bar(range(len(labels)), values, color=color, edgecolor="none")
        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                    f"{val}", ha="center", va="bottom", fontsize=9,
                    color=COLORS["text"])
        ax.set_xticks(range(len(labels)))
        ax.set_xticklabels(labels, rotation=30, ha="right", fontsize=9)
        ax.set_title(_persian(title), fontsize=12, pad=12)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(axis="y", linestyle="--", alpha=0.3)
        self.canvas.draw()

    # ---------- نمودار دایره‌ای ----------
    def plot_pie(self, items: Sequence[Tuple[str, int]], title: str = ""):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        if not items:
            ax.set_axis_off()
            self.canvas.draw()
            return
        labels = [_persian(str(k)) for k, _ in items]
        values = [v for _, v in items]
        palette = [COLORS["primary"], COLORS["accent"], COLORS["pink"],
                   COLORS["success"], COLORS["warning"], COLORS["yellow"],
                   COLORS["blue"], COLORS["danger"]]
        wedges, _texts, autotexts = ax.pie(
            values, labels=labels, autopct="%1.0f%%", startangle=90,
            colors=palette[: len(values)], textprops={"color": COLORS["text"], "fontsize": 9},
            wedgeprops={"edgecolor": COLORS["bg"], "linewidth": 2},
        )
        for at in autotexts:
            at.set_color("white")
            at.set_fontsize(9)
            at.set_fontweight("bold")
        ax.set_title(_persian(title), fontsize=12, pad=12)
        self.canvas.draw()
