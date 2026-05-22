"""خروجی نتایج تحلیل به Excel و CSV"""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple

from .analyzer import AnalysisResult


def _rows_from_counter(items: Iterable[Tuple[str, int]]) -> List[List]:
    return [[k, v] for k, v in items]


def export_excel(result: AnalysisResult, path: str | Path) -> None:
    """کل نتایج تحلیل را در یک فایل xlsx چندبرگه ذخیره می‌کند."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    wb = Workbook()

    # برگه خلاصه
    ws = wb.active
    ws.title = "Summary"
    summary_rows = [
        ["شاخص", "مقدار"],
        ["کل پیام‌ها", result.total_messages],
        ["پیام‌های متن‌دار", result.text_messages],
        ["پیام‌های بدون متن", result.empty_messages],
        ["کاربران یکتا", result.unique_senders],
        ["کل کاراکترها", result.total_chars],
        ["کل کلمات", result.total_words],
        ["میانگین طول", round(result.avg_length, 2)],
        ["میانگین کلمات", round(result.avg_words, 2)],
        ["پیام‌های فارسی", result.persian_messages],
        ["شامل لینک", result.contains_url],
        ["شامل منشن", result.contains_mention],
        ["شامل هشتگ", result.contains_hashtag],
        ["شامل ایموجی", result.contains_emoji],
    ]
    for row in summary_rows:
        ws.append(row)
    _format_header(ws)

    sheets: list[tuple[str, Sequence[str], list]] = [
        ("Top Words", ["Word", "Count"], _rows_from_counter(result.top_words(500))),
        ("Top Mentions", ["Mention", "Count"], _rows_from_counter(result.top_mentions(500))),
        ("Top Hashtags", ["Hashtag", "Count"], _rows_from_counter(result.top_hashtags(500))),
        ("Top URLs", ["URL", "Count"], _rows_from_counter(result.top_urls(500))),
        ("Top Domains", ["Domain", "Count"], _rows_from_counter(result.top_domains(500))),
        ("Top Emojis", ["Emoji", "Count"], _rows_from_counter(result.top_emojis(500))),
        ("Users", ["Sender ID", "Messages", "Words", "Chars"],
         [[s, c, result.sender_word_counter.get(s, 0),
           result.sender_char_counter.get(s, 0)]
          for s, c in result.sender_msg_counter.most_common()]),
    ]

    for name, headers, rows in sheets:
        sh = wb.create_sheet(name)
        sh.append(list(headers))
        for r in rows:
            sh.append(r)
        _format_header(sh)

    # برگه پیام‌ها
    sh = wb.create_sheet("Messages")
    sh.append(["#", "Sender ID", "Length", "Text"])
    for m in result.messages:
        sh.append([m.index + 1, m.sender_id, m.length, m.text or ""])
    _format_header(sh)

    wb.save(str(path))


def _format_header(ws):
    from openpyxl.styles import Alignment, Font, PatternFill
    fill = PatternFill("solid", fgColor="8B5CF6")
    font = Font(bold=True, color="FFFFFF")
    for cell in ws[1]:
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for col in ws.columns:
        max_len = 10
        for cell in col:
            try:
                v = str(cell.value) if cell.value is not None else ""
                if len(v) > max_len:
                    max_len = min(80, len(v))
            except Exception:
                pass
        ws.column_dimensions[col[0].column_letter].width = max_len + 2


def export_csv(result: AnalysisResult, path: str | Path) -> None:
    """خروجی CSV ساده از پیام‌ها."""
    p = Path(path)
    with p.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["#", "sender_id", "length", "text"])
        for m in result.messages:
            w.writerow([m.index + 1, m.sender_id, m.length, m.text or ""])
