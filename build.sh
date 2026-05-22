#!/usr/bin/env bash
# ساخت اجرایی پرتابل (لینوکس - برای تست توسعه)
set -e

if [ ! -d ".venv" ]; then
    python -m venv .venv
fi
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pyinstaller

rm -rf build dist

pyinstaller retwitt.spec --noconfirm --clean

echo "ساخت کامل شد! خروجی در dist/"
