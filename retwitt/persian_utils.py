"""ابزارهای پردازش متن فارسی - نرمال‌سازی، توکن‌سازی، استخراج"""
import re
from typing import List, Tuple

from .stopwords import PERSIAN_STOPWORDS


# -- جداول نرمال‌سازی -------------------------------------------------------

# جایگزینی حروف عربی با فارسی
_ARABIC_TO_PERSIAN = str.maketrans({
    "ي": "ی", "ك": "ک", "ة": "ه", "ۀ": "ه", "ؤ": "و",
    "إ": "ا", "أ": "ا", "آ": "آ",
    # ارقام عربی → فارسی
    "٠": "۰", "١": "۱", "٢": "۲", "٣": "۳", "٤": "۴",
    "٥": "۵", "٦": "۶", "٧": "۷", "٨": "۸", "٩": "۹",
})

# اعراب و علامت‌های مزاحم
_DIACRITICS = re.compile(
    r"[\u064B-\u0652\u0670\u0640\u200c\u200d\u200e\u200f\ufeff]"
)

# الگوها
URL_PATTERN = re.compile(r"https?://\S+|t\.co/\S+|www\.\S+", re.IGNORECASE)
MENTION_PATTERN = re.compile(r"@([A-Za-z0-9_]{1,30})")
HASHTAG_PATTERN = re.compile(r"#([\w\u0600-\u06FF_]+)")
EMOJI_PATTERN = re.compile(
    "["
    "\U0001F300-\U0001F5FF"   # symbols & pictographs
    "\U0001F600-\U0001F64F"   # emoticons
    "\U0001F680-\U0001F6FF"   # transport & map
    "\U0001F700-\U0001F77F"
    "\U0001F900-\U0001F9FF"
    "\U0001FA00-\U0001FAFF"
    "\u2600-\u26FF"
    "\u2700-\u27BF"
    "]",
    flags=re.UNICODE,
)


def normalize(text: str) -> str:
    """نرمال‌سازی متن فارسی: حذف اعراب، یکدست‌سازی حروف."""
    if not text:
        return ""
    text = text.translate(_ARABIC_TO_PERSIAN)
    text = _DIACRITICS.sub("", text)
    # حذف فاصله‌های اضافی
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_urls(text: str) -> List[str]:
    return URL_PATTERN.findall(text or "")


def extract_mentions(text: str) -> List[str]:
    return ["@" + m for m in MENTION_PATTERN.findall(text or "")]


def extract_hashtags(text: str) -> List[str]:
    return ["#" + h for h in HASHTAG_PATTERN.findall(text or "")]


def extract_emojis(text: str) -> List[str]:
    return EMOJI_PATTERN.findall(text or "")


def clean_for_tokens(text: str) -> str:
    """متن را برای توکن‌سازی پاکسازی می‌کند: حذف URL، منشن، هشتگ، ایموجی."""
    if not text:
        return ""
    text = URL_PATTERN.sub(" ", text)
    text = MENTION_PATTERN.sub(" ", text)
    text = HASHTAG_PATTERN.sub(" ", text)
    text = EMOJI_PATTERN.sub(" ", text)
    text = normalize(text)
    return text


_TOKEN_RE = re.compile(r"[\u0600-\u06FFA-Za-z][\u0600-\u06FFA-Za-z\u200c]*")


def tokenize(text: str, min_len: int = 2) -> List[str]:
    """متن را به کلمات جدا می‌کند، stopwords را حذف می‌کند."""
    cleaned = clean_for_tokens(text)
    tokens = _TOKEN_RE.findall(cleaned)
    out = []
    for t in tokens:
        if len(t) < min_len:
            continue
        if t in PERSIAN_STOPWORDS:
            continue
        out.append(t)
    return out


def has_persian(text: str) -> bool:
    return bool(re.search(r"[\u0600-\u06FF]", text or ""))


def char_stats(text: str) -> Tuple[int, int]:
    """تعداد کاراکتر و تعداد کلمات."""
    if not text:
        return 0, 0
    return len(text), len(text.split())
