# ریتوییت — Retwitt

تحلیلگر گرافیکی **پیام‌های فارسی** از فایل JSON. یک برنامه دسکتاپ مدرن و حرفه‌ای با تم تاریک نئونی، ساخته‌شده با PySide6.

> ساختار JSON پشتیبانی‌شده:
> ```json
> [
>   { "text": "متن پیام", "sender_id": "12345" },
>   { "text": null,        "sender_id": "67890" }
> ]
> ```

## ✨ قابلیت‌ها

- 📊 **داشبورد** — کارت‌های آماری گرادیانتی + ۴ نمودار خلاصه
- 👥 **تحلیل کاربران** — فعال‌ترین فرستندگان، تعداد پیام، کلمات و کاراکتر
- 🔤 **تحلیل محتوا** — کلمات پرتکرار، منشن‌ها (`@user`)، هشتگ‌ها (`#tag`)، لینک‌ها و ایموجی‌ها
- ☁️ **ابر کلمات** — با پشتیبانی صحیح متن فارسی (reshape + bidi)
- 🔍 **جستجو و فیلتر** — متن، کاربر، نوع محتوا
- ⬇️ **خروجی Excel/CSV** — گزارش چندبرگه‌ای با همه آمار
- 🎨 **رابط فارسی RTL** — تم تاریک، فونت Vazirmatn، گرادیانت‌های زیبا
- 📦 **پرتابل** — قابل تبدیل به یک فایل `.exe` ویندوزی

## 🛠 تکنولوژی

| لایه | ابزار |
|------|--------|
| GUI | PySide6 (Qt 6) |
| تحلیل داده | Python stdlib + Counter |
| نمودارها | matplotlib |
| ابر کلمات | wordcloud + arabic-reshaper + python-bidi |
| خروجی | openpyxl، csv |
| توزیع | PyInstaller |

## 🚀 اجرای توسعه

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
python main.py
```

می‌توانید فایل `sample.json` در ریشه پروژه را برای تست استفاده کنید.

## 📦 ساخت .exe پرتابل (ویندوز)

روی ویندوز:

```bat
build.bat
```

خروجی در `dist\Retwitt.exe` قرار می‌گیرد و می‌توانید آن را روی هر سیستم ویندوزی بدون نصب پایتون اجرا کنید.

## 📁 ساختار پروژه

```
TS/
├── main.py                   # نقطه ورود
├── requirements.txt
├── retwitt.spec              # تنظیمات PyInstaller
├── build.bat / build.sh      # اسکریپت‌های ساخت
├── sample.json               # داده نمونه
└── retwitt/
    ├── app.py                # MainWindow
    ├── analyzer.py           # موتور تحلیل
    ├── persian_utils.py      # ابزار متن فارسی
    ├── stopwords.py          # کلمات ایست فارسی
    ├── styles.py             # تم QSS و گرادیانت‌ها
    ├── exporter.py           # خروجی Excel/CSV
    └── widgets/
        ├── sidebar.py
        ├── welcome_view.py
        ├── dashboard_view.py
        ├── users_view.py
        ├── text_view.py
        ├── wordcloud_view.py
        ├── search_view.py
        ├── stat_card.py
        └── chart_widget.py
```

## 🎨 پالت رنگ

| نقش | رنگ |
|------|------|
| پس‌زمینه | `#0a0e1a` |
| کارت | `#161d33` |
| اصلی (بنفش) | `#8b5cf6` |
| تأکید (سایان) | `#06b6d4` |
| صورتی | `#ec4899` |
| سبز موفقیت | `#10b981` |

## 📜 مجوز

ساخته شده با ❤️ — استفاده آزاد.
