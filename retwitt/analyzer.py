"""موتور تحلیل داده‌ها - بارگذاری JSON و استخراج آمار"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

from . import persian_utils as pu


@dataclass
class Message:
    """یک پیام تک."""
    text: Optional[str]
    sender_id: str
    index: int = 0

    @property
    def has_text(self) -> bool:
        return bool(self.text and self.text.strip())

    @property
    def length(self) -> int:
        return len(self.text or "")

    @property
    def word_count(self) -> int:
        return len((self.text or "").split())


@dataclass
class AnalysisResult:
    """نتیجه‌ی یک تحلیل کامل."""
    messages: List[Message] = field(default_factory=list)

    # آمار کلی
    total_messages: int = 0
    text_messages: int = 0       # پیام‌های دارای متن
    empty_messages: int = 0      # پیام‌های null یا خالی
    unique_senders: int = 0
    total_chars: int = 0
    total_words: int = 0
    avg_length: float = 0.0
    avg_words: float = 0.0
    longest_text: str = ""
    shortest_text: str = ""

    # شمارش‌ها
    word_counter: Counter = field(default_factory=Counter)
    mention_counter: Counter = field(default_factory=Counter)
    hashtag_counter: Counter = field(default_factory=Counter)
    url_counter: Counter = field(default_factory=Counter)
    emoji_counter: Counter = field(default_factory=Counter)
    sender_msg_counter: Counter = field(default_factory=Counter)
    sender_word_counter: Counter = field(default_factory=Counter)
    sender_char_counter: Counter = field(default_factory=Counter)
    domain_counter: Counter = field(default_factory=Counter)

    # شاخص‌های تکمیلی
    persian_messages: int = 0
    contains_url: int = 0
    contains_mention: int = 0
    contains_hashtag: int = 0
    contains_emoji: int = 0

    # ----- متدهای کمکی برای UI -----

    def top_words(self, n: int = 30) -> List[Tuple[str, int]]:
        return self.word_counter.most_common(n)

    def top_mentions(self, n: int = 20) -> List[Tuple[str, int]]:
        return self.mention_counter.most_common(n)

    def top_hashtags(self, n: int = 20) -> List[Tuple[str, int]]:
        return self.hashtag_counter.most_common(n)

    def top_urls(self, n: int = 20) -> List[Tuple[str, int]]:
        return self.url_counter.most_common(n)

    def top_emojis(self, n: int = 20) -> List[Tuple[str, int]]:
        return self.emoji_counter.most_common(n)

    def top_users(self, n: int = 20) -> List[Tuple[str, int]]:
        return self.sender_msg_counter.most_common(n)

    def top_domains(self, n: int = 10) -> List[Tuple[str, int]]:
        return self.domain_counter.most_common(n)

    def length_distribution(self, bins: Optional[List[int]] = None) -> List[Tuple[str, int]]:
        """توزیع طول پیام‌ها در بازه‌های دلخواه."""
        if bins is None:
            bins = [0, 20, 50, 100, 200, 280, 500, 1000, 5000]
        labels = []
        counts = [0] * (len(bins) - 1)
        for i in range(len(bins) - 1):
            lo, hi = bins[i], bins[i + 1]
            labels.append(f"{lo}-{hi}")
        for m in self.messages:
            if not m.has_text:
                continue
            L = m.length
            for i in range(len(bins) - 1):
                if bins[i] <= L < bins[i + 1]:
                    counts[i] += 1
                    break
        return list(zip(labels, counts))


# ----- بارگذاری و تحلیل ---------------------------------------------------

def load_json(path: str | Path) -> List[Dict[str, Any]]:
    """فایل JSON را بارگذاری می‌کند. فرمت‌های مختلف را تحمل می‌کند."""
    p = Path(path)
    raw = p.read_text(encoding="utf-8", errors="replace").strip()

    # حالت ۱: فایل JSON استاندارد (لیست یا dict)
    try:
        data = json.loads(raw)
        if isinstance(data, dict):
            # ممکن است داده در یک کلید قرار گرفته باشد
            for key in ("messages", "data", "items", "tweets", "results"):
                if key in data and isinstance(data[key], list):
                    return data[key]
            return [data]
        if isinstance(data, list):
            return data
    except json.JSONDecodeError:
        pass

    # حالت ۲: لیست بدون [ ] (مانند ساختار ارسال‌شده توسط کاربر)
    wrapped = "[" + raw.rstrip(",") + "]"
    try:
        data = json.loads(wrapped)
        if isinstance(data, list):
            return data
    except json.JSONDecodeError:
        pass

    # حالت ۳: NDJSON (هر خط یک JSON)
    items: List[Dict[str, Any]] = []
    for line in raw.splitlines():
        line = line.strip().rstrip(",")
        if not line:
            continue
        try:
            obj = json.loads(line)
            if isinstance(obj, dict):
                items.append(obj)
        except json.JSONDecodeError:
            continue
    if items:
        return items

    raise ValueError("فرمت فایل JSON پشتیبانی نمی‌شود.")


def _domain_of(url: str) -> str:
    """دامنه را از URL استخراج می‌کند."""
    u = url.strip()
    u = u.replace("https://", "").replace("http://", "").replace("www.", "")
    return u.split("/", 1)[0].lower() or url


def analyze(records: Iterable[Dict[str, Any]]) -> AnalysisResult:
    """تحلیل کامل لیستی از رکوردها (هر کدام text + sender_id)."""
    result = AnalysisResult()

    longest = ("", -1)
    shortest = ("", 10**9)

    for idx, rec in enumerate(records):
        if not isinstance(rec, dict):
            continue
        text = rec.get("text")
        sender_id = str(rec.get("sender_id") or rec.get("user_id") or "نامشخص")

        msg = Message(text=text, sender_id=sender_id, index=idx)
        result.messages.append(msg)
        result.total_messages += 1
        result.sender_msg_counter[sender_id] += 1

        if not msg.has_text:
            result.empty_messages += 1
            continue

        result.text_messages += 1
        L = msg.length
        result.total_chars += L
        result.sender_char_counter[sender_id] += L

        wc = msg.word_count
        result.total_words += wc
        result.sender_word_counter[sender_id] += wc

        if L > longest[1]:
            longest = (text, L)
        if L < shortest[1]:
            shortest = (text, L)

        if pu.has_persian(text):
            result.persian_messages += 1

        # استخراج‌ها
        urls = pu.extract_urls(text)
        if urls:
            result.contains_url += 1
            for u in urls:
                result.url_counter[u] += 1
                result.domain_counter[_domain_of(u)] += 1

        mentions = pu.extract_mentions(text)
        if mentions:
            result.contains_mention += 1
            result.mention_counter.update(mentions)

        hashtags = pu.extract_hashtags(text)
        if hashtags:
            result.contains_hashtag += 1
            result.hashtag_counter.update(hashtags)

        emojis = pu.extract_emojis(text)
        if emojis:
            result.contains_emoji += 1
            result.emoji_counter.update(emojis)

        # توکن‌سازی برای فراوانی کلمات
        tokens = pu.tokenize(text)
        if tokens:
            result.word_counter.update(tokens)

    result.unique_senders = len(result.sender_msg_counter)
    if result.text_messages:
        result.avg_length = result.total_chars / result.text_messages
        result.avg_words = result.total_words / result.text_messages
    result.longest_text = longest[0] if longest[1] >= 0 else ""
    result.shortest_text = shortest[0] if shortest[1] < 10**9 else ""

    return result


def analyze_file(path: str | Path) -> AnalysisResult:
    return analyze(load_json(path))
