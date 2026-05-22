"""پنجره اصلی برنامه ریتوییت"""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from PySide6.QtCore import QThread, Qt, Signal
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QFileDialog, QHBoxLayout, QMainWindow, QMessageBox, QProgressBar,
    QStackedWidget, QStatusBar, QToolBar, QWidget
)

from . import __app_name__, __version__
from .analyzer import AnalysisResult, analyze_file
from .exporter import export_csv, export_excel
from .widgets.dashboard_view import DashboardView
from .widgets.search_view import SearchView
from .widgets.sidebar import Sidebar
from .widgets.text_view import TextView
from .widgets.users_view import UsersView
from .widgets.welcome_view import WelcomeView
from .widgets.wordcloud_view import WordCloudView


# ----- ترد بارگذاری و تحلیل (تا UI فریز نکند) -------------------------

class AnalyzeWorker(QThread):
    finished_ok = Signal(object)
    failed = Signal(str)

    def __init__(self, path: str):
        super().__init__()
        self.path = path

    def run(self):  # noqa: D401
        try:
            result = analyze_file(self.path)
            self.finished_ok.emit(result)
        except Exception as exc:  # pragma: no cover
            self.failed.emit(str(exc))


# ----- پنجره اصلی -----------------------------------------------------

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{__app_name__} — تحلیلگر پیام‌های فارسی")
        self.resize(1280, 820)
        self.setMinimumSize(1080, 700)

        self._result: Optional[AnalysisResult] = None
        self._worker: Optional[AnalyzeWorker] = None
        self._current_path: Optional[str] = None

        self._build_ui()
        self._build_menu()
        self._build_statusbar()

    # ---------- ساخت UI ----------
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # نوار کناری
        self.sidebar = Sidebar()
        self.sidebar.page_changed.connect(self._switch_page)
        layout.addWidget(self.sidebar)

        # محتوا
        self.stack = QStackedWidget()
        self.stack.setObjectName("contentArea")

        self.welcome = WelcomeView()
        self.welcome.open_clicked.connect(self.open_file_dialog)
        self.welcome.file_dropped.connect(self.load_file)

        self.dashboard = DashboardView()
        self.users_view = UsersView()
        self.text_view = TextView()
        self.wc_view = WordCloudView()
        self.search_view = SearchView()

        self.stack.addWidget(self.welcome)        # 0 → welcome
        self.stack.addWidget(self.dashboard)      # 1
        self.stack.addWidget(self.users_view)     # 2
        self.stack.addWidget(self.text_view)      # 3
        self.stack.addWidget(self.wc_view)        # 4
        self.stack.addWidget(self.search_view)    # 5

        layout.addWidget(self.stack, 1)

        # شروع روی صفحه welcome و سایدبار غیرفعال تا فایل بارگذاری شود
        self.stack.setCurrentWidget(self.welcome)
        self.sidebar.setEnabled(False)

    def _build_menu(self):
        bar = self.menuBar()

        file_menu = bar.addMenu("&فایل")
        act_open = QAction("📂  بازکردن JSON...", self)
        act_open.setShortcut("Ctrl+O")
        act_open.triggered.connect(self.open_file_dialog)
        file_menu.addAction(act_open)

        act_reload = QAction("🔄  بازخوانی", self)
        act_reload.setShortcut("F5")
        act_reload.triggered.connect(self._reload)
        file_menu.addAction(act_reload)

        file_menu.addSeparator()

        self.act_export_xlsx = QAction("⬇️  خروجی Excel...", self)
        self.act_export_xlsx.triggered.connect(self._export_excel)
        self.act_export_xlsx.setEnabled(False)
        file_menu.addAction(self.act_export_xlsx)

        self.act_export_csv = QAction("⬇️  خروجی CSV...", self)
        self.act_export_csv.triggered.connect(self._export_csv)
        self.act_export_csv.setEnabled(False)
        file_menu.addAction(self.act_export_csv)

        file_menu.addSeparator()
        act_exit = QAction("خروج", self)
        act_exit.setShortcut("Ctrl+Q")
        act_exit.triggered.connect(self.close)
        file_menu.addAction(act_exit)

        help_menu = bar.addMenu("&راهنما")
        act_about = QAction("درباره ریتوییت", self)
        act_about.triggered.connect(self._about)
        help_menu.addAction(act_about)

    def _build_statusbar(self):
        sb = QStatusBar()
        self.setStatusBar(sb)
        self.progress = QProgressBar()
        self.progress.setMaximumWidth(180)
        self.progress.setRange(0, 0)  # حالت نامحدود
        self.progress.hide()
        sb.addPermanentWidget(self.progress)
        sb.showMessage("آماده — یک فایل JSON بارگذاری کنید")

    # ---------- منطق ----------
    def _switch_page(self, idx: int):
        """0..4 سایدبار به ایندکس‌های stack نگاشت می‌شوند (1..5)."""
        if not self._result:
            return
        self.stack.setCurrentIndex(idx + 1)

    def open_file_dialog(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "انتخاب فایل JSON", "", "JSON (*.json *.ndjson *.txt);;All Files (*)"
        )
        if path:
            self.load_file(path)

    def _reload(self):
        if self._current_path:
            self.load_file(self._current_path)

    def load_file(self, path: str):
        self._current_path = path
        self.statusBar().showMessage(f"در حال تحلیل: {Path(path).name} ...")
        self.progress.show()
        self.sidebar.setEnabled(False)

        self._worker = AnalyzeWorker(path)
        self._worker.finished_ok.connect(self._on_analysis_ok)
        self._worker.failed.connect(self._on_analysis_failed)
        self._worker.start()

    def _on_analysis_ok(self, result: AnalysisResult):
        self._result = result
        self.dashboard.update_data(result)
        self.users_view.update_data(result)
        self.text_view.update_data(result)
        self.wc_view.update_data(result)
        self.search_view.update_data(result)

        self.sidebar.setEnabled(True)
        self.sidebar.set_current(0)
        self.stack.setCurrentWidget(self.dashboard)
        self.progress.hide()
        self.act_export_xlsx.setEnabled(True)
        self.act_export_csv.setEnabled(True)

        self.statusBar().showMessage(
            f"✅ تحلیل کامل شد — {result.total_messages:,} پیام، "
            f"{result.unique_senders:,} کاربر یکتا  |  "
            f"{Path(self._current_path).name if self._current_path else ''}"
        )

    def _on_analysis_failed(self, message: str):
        self.progress.hide()
        self.sidebar.setEnabled(False)
        self.statusBar().showMessage("❌ خطا در تحلیل")
        QMessageBox.critical(self, "خطا در تحلیل فایل", message)

    def _export_excel(self):
        if not self._result:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "ذخیره خروجی Excel", "retwitt-report.xlsx",
            "Excel (*.xlsx)"
        )
        if not path:
            return
        try:
            export_excel(self._result, path)
            QMessageBox.information(
                self, "ذخیره شد", f"گزارش با موفقیت ذخیره شد:\n{path}"
            )
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"ذخیره ناموفق:\n{e}")

    def _export_csv(self):
        if not self._result:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "ذخیره CSV", "retwitt-messages.csv", "CSV (*.csv)"
        )
        if not path:
            return
        try:
            export_csv(self._result, path)
            QMessageBox.information(
                self, "ذخیره شد", f"فایل CSV با موفقیت ذخیره شد:\n{path}"
            )
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"ذخیره ناموفق:\n{e}")

    def _about(self):
        QMessageBox.about(
            self, "درباره ریتوییت",
            f"<h2>ریتوییت</h2>"
            f"<p>تحلیلگر گرافیکی پیام‌های فارسی از فایل JSON</p>"
            f"<p>نسخه {__version__}</p>"
            f"<p>قابلیت‌ها: داشبورد، تحلیل کاربران، تحلیل محتوا، "
            f"ابر کلمات، جستجو و فیلتر، خروجی Excel/CSV</p>"
        )
