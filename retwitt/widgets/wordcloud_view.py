"""ابر کلمات با پشتیبانی فارسی"""
from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QFileDialog, QFrame, QHBoxLayout, QLabel, QPushButton, QSpinBox,
    QVBoxLayout, QWidget
)

from ..analyzer import AnalysisResult
from ..styles import COLORS


class WordCloudView(QWidget):
    def __init__(self):
        super().__init__()
        self._result: Optional[AnalysisResult] = None
        self._pixmap: Optional[QPixmap] = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        title = QLabel("ابر کلمات")
        title.setObjectName("pageTitle")
        subtitle = QLabel("نمای بصری از پرتکرارترین کلمات (متناسب فارسی)")
        subtitle.setObjectName("pageSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        # کنترل‌ها
        controls = QHBoxLayout()
        controls.setSpacing(10)
        controls.addWidget(QLabel("تعداد کلمات:"))
        self.spin = QSpinBox()
        self.spin.setRange(20, 500)
        self.spin.setValue(120)
        self.spin.valueChanged.connect(self._regenerate)
        controls.addWidget(self.spin)

        self.refresh_btn = QPushButton("🔄  ساخت مجدد")
        self.refresh_btn.clicked.connect(self._regenerate)
        controls.addWidget(self.refresh_btn)

        self.save_btn = QPushButton("💾  ذخیره به PNG")
        self.save_btn.clicked.connect(self._save)
        controls.addWidget(self.save_btn)
        controls.addStretch()
        layout.addLayout(controls)

        # ظرف نمایش
        self.card = QFrame()
        self.card.setObjectName("card")
        cl = QVBoxLayout(self.card)
        cl.setContentsMargins(16, 16, 16, 16)
        self.image_label = QLabel("برای ساخت ابر کلمات، فایل JSON را بارگذاری کنید")
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet(
            f"color: {COLORS['text_muted']}; font-size: 14px; background: transparent;"
        )
        self.image_label.setMinimumHeight(420)
        cl.addWidget(self.image_label)
        layout.addWidget(self.card, 1)

    # ----- API -----
    def update_data(self, result: AnalysisResult):
        self._result = result
        self._regenerate()

    def _regenerate(self):
        if not self._result:
            return
        n = self.spin.value()
        items = self._result.top_words(n)
        if not items:
            self.image_label.setText("کلمه‌ای برای نمایش وجود ندارد.")
            return

        try:
            from wordcloud import WordCloud
        except Exception as e:
            self.image_label.setText(
                f"کتابخانه wordcloud نصب نیست:\n{e}\n"
                "pip install wordcloud arabic-reshaper python-bidi"
            )
            return

        # تبدیل متن فارسی به شکل صحیح برای رندر
        try:
            import arabic_reshaper
            from bidi.algorithm import get_display

            def shape(t: str) -> str:
                return get_display(arabic_reshaper.reshape(t))
        except Exception:
            def shape(t: str) -> str:
                return t

        freq = {shape(k): v for k, v in items}

        # یافتن فونت فارسی
        font_path = None
        candidates = [
            Path(__file__).resolve().parents[1] / "resources" / "fonts" / "Vazirmatn-Regular.ttf",
        ]
        # فونت‌های ویندوزی
        win_fonts = [
            r"C:\Windows\Fonts\Tahoma.ttf",
            r"C:\Windows\Fonts\BNazanin.ttf",
            r"C:\Windows\Fonts\Vazirmatn-Regular.ttf",
        ]
        for c in candidates + [Path(p) for p in win_fonts]:
            if Path(c).exists():
                font_path = str(c)
                break

        wc = WordCloud(
            width=1100,
            height=560,
            background_color=COLORS["card"],
            font_path=font_path,
            colormap="cool",
            prefer_horizontal=0.92,
            margin=4,
            min_font_size=10,
            max_words=n,
        ).generate_from_frequencies(freq)

        img = wc.to_image()
        buf = BytesIO()
        img.save(buf, format="PNG")
        qimg = QImage.fromData(buf.getvalue(), "PNG")
        self._pixmap = QPixmap.fromImage(qimg)
        self._render_pixmap()

    def _render_pixmap(self):
        if not self._pixmap:
            return
        scaled = self._pixmap.scaled(
            self.image_label.size(),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation,
        )
        self.image_label.setPixmap(scaled)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._render_pixmap()

    def _save(self):
        if not self._pixmap:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "ذخیره ابر کلمات", "wordcloud.png", "PNG Image (*.png)"
        )
        if path:
            self._pixmap.save(path, "PNG")
