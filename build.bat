@echo off
REM ساخت فایل Retwitt.exe پرتابل برای ویندوز
chcp 65001 > nul
echo ============================================
echo   ساخت برنامه پرتابل ریتوییت (Windows)
echo ============================================

REM ایجاد محیط مجازی در صورت نبود
if not exist .venv (
    echo [1/4] ایجاد محیط مجازی...
    python -m venv .venv
)

call .venv\Scripts\activate.bat

echo [2/4] نصب وابستگی‌ها...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pyinstaller

echo [3/4] پاک‌سازی build قبلی...
if exist build rmdir /S /Q build
if exist dist rmdir /S /Q dist

echo [4/4] ساخت .exe ...
pyinstaller retwitt.spec --noconfirm --clean

echo.
echo ============================================
echo   ساخت کامل شد!
echo   مسیر فایل پرتابل: dist\Retwitt.exe
echo ============================================
pause
