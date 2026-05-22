# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec برای ساخت Retwitt.exe پرتابل (تک‌فایل).

نحوه‌ی استفاده:
    pyinstaller retwitt.spec --noconfirm
"""
from pathlib import Path

block_cipher = None

ROOT = Path(SPECPATH)

datas = []

# اگر فونت Vazirmatn در پوشه resources وجود دارد، آن را پکیج می‌کنیم
font_path = ROOT / "retwitt" / "resources" / "fonts" / "Vazirmatn-Regular.ttf"
if font_path.exists():
    datas.append((str(font_path), "retwitt/resources/fonts"))

a = Analysis(
    ["main.py"],
    pathex=[str(ROOT)],
    binaries=[],
    datas=datas,
    hiddenimports=[
        "PySide6.QtCore",
        "PySide6.QtGui",
        "PySide6.QtWidgets",
        "matplotlib.backends.backend_qtagg",
        "wordcloud",
        "arabic_reshaper",
        "bidi.algorithm",
        "openpyxl",
        "pandas",
        "PIL",
        "numpy",
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter", "PyQt5", "PyQt6"],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="Retwitt",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,            # بدون پنجره کنسول
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,                # اگر آیکن .ico دارید اینجا قرار دهید
)
