"""
ریتوییت | Retwitt
نقطه ورود برنامه - تحلیلگر گرافیکی پیام‌های فارسی از فایل JSON
"""
import sys
import os
from pathlib import Path

# اطمینان از این‌که پکیج retwitt پیدا می‌شود وقتی به صورت .exe پرتابل اجرا شود
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QFont, QFontDatabase

from retwitt.app import MainWindow
from retwitt.styles import APP_STYLESHEET, load_persian_font


def main() -> int:
    # تنظیمات اولیه برای رندر بهتر روی ویندوز
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("Retwitt")
    app.setApplicationDisplayName("ریتوییت")
    app.setOrganizationName("Retwitt")

    # جهت راست‌چین و فونت فارسی
    app.setLayoutDirection(Qt.RightToLeft)
    family = load_persian_font()
    if family:
        app.setFont(QFont(family, 10))

    # استایل کلی
    app.setStyleSheet(APP_STYLESHEET)

    window = MainWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
