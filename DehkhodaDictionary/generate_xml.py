#!/usr/bin/env python3
"""Convert Dehkhoda SQLite database to Apple Dictionary XML format."""

import sqlite3
import html
import re
import sys
import os
from collections import OrderedDict

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'database.db')
OUTPUT_PATH = os.path.join(os.path.dirname(__file__), 'Dehkhoda.xml')

PERSIAN_DIGITS = '۰۱۲۳۴۵۶۷۸۹'


def to_persian_num(n):
    """Convert an integer to Persian/Arabic numeral string."""
    return ''.join(PERSIAN_DIGITS[int(d)] for d in str(n))


def escape_xml(text):
    """Escape text for XML, handling None."""
    if not text:
        return ""
    text = html.escape(text, quote=True)
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', text)
    return text


def get_first_line(text):
    """Extract the first line of text for use as a summary."""
    first = text.split('\n', 1)[0].strip()
    if len(first) > 120:
        first = first[:120] + '…'
    return first


def is_single_line(text):
    """Check if text is effectively a single line (no meaningful content after first line)."""
    lines = [l for l in text.split('\n') if l.strip()]
    return len(lines) <= 1


def format_sense(text, has_bullet=False):
    """Format a single sense. If ':' in first line, split into
    title (normal color) and detail (dimmer, indented, next line).
    Otherwise show as-is. Adds bullet marker when multiple meanings."""
    if not text.strip():
        return ""
    bullet = '<span class="bullet">&#x25C6;</span>&#x2002;' if has_bullet else ''
    first_line = text.split('\n', 1)[0]
    colon_pos = first_line.find(':')
    if colon_pos != -1 and colon_pos < 60:
        head = escape_xml(first_line[:colon_pos].strip())
        after_first = first_line[colon_pos + 1:]
        rest = after_first + ('\n' + text.split('\n', 1)[1] if '\n' in text else '')
        rest = rest.lstrip(' \n')
        return (
            f'<div class="sense">'
            f'{bullet}<span class="meaning-head">{head}:</span>'
            f'<div class="meaning-detail">{escape_xml(rest)}</div>'
            f'</div>'
        )
    elif '\n' in text and not is_single_line(text):
        first, rest = text.split('\n', 1)
        rest = rest.lstrip(' \n')
        return (
            f'<div class="sense">'
            f'{bullet}<span class="meaning-head">{escape_xml(first)}</span>'
            f'<div class="meaning-detail">{escape_xml(rest)}</div>'
            f'</div>'
        )
    else:
        return f'<div class="sense">{bullet}{escape_xml(text)}</div>'


def is_compact(text):
    """Check if explanation is short enough for compact display."""
    if not text:
        return False
    if '||' in text:
        return False
    lines = [l for l in text.split('\n') if l.strip()]
    return len(lines) <= 1 and len(text) < 150


def format_explanation(text):
    """Format explanation text, splitting || into senses.
    Preserves all original newlines and whitespace."""
    if not text:
        return ""
    parts = re.split(r' ?\|\| ?', text)
    parts = [p.strip() for p in parts if p.strip()]
    has_bullet = len(parts) > 1
    return ''.join(format_sense(p, has_bullet=has_bullet) for p in parts)


def format_single_row(pron, pos, explanation, heading_num=None, word=None):
    """Format a single DB row into HTML content."""
    parts = []
    if heading_num is not None:
        pn = to_persian_num(heading_num)
        label = f'<span class="entry-num-digit">{pn}</span>&#x2003;{word}' if word else pn
        parts.append(f'<div class="entry-section"><h2 class="entry-num">{label}</h2>')
    # Pronunciation & POS on same line
    meta = []
    if pron and pron.strip():
        meta.append(f'<span class="pronunciation">/{escape_xml(pron.strip())}/</span>')
    if pos and pos.strip():
        meta.append(f'<span class="pos">{escape_xml(pos.strip())}</span>')
    if meta:
        parts.append(f'  <div class="meta">{" ".join(meta)}</div>')
    # Explanation
    if explanation and explanation.strip():
        compact_cls = ' compact' if heading_num is None and is_compact(explanation.strip()) else ''
        formatted = format_explanation(explanation.strip())
        parts.append(f'  <div class="explanation{compact_cls}">{formatted}</div>')
    if heading_num is not None:
        parts.append('</div>')
    return '\n'.join(parts)


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None

    print(f"Reading database from {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM words")
    total = cursor.fetchone()[0]
    effective = limit if limit else total
    print(f"Total entries in DB: {total}, generating: {effective}")

    # Fetch all rows and group by word
    query = "SELECT id, word, pron_guide, pos_guide, explanation FROM words ORDER BY id"
    if limit:
        query += f" LIMIT {limit}"
    cursor.execute(query)

    # Group rows by word, preserving order of first appearance
    grouped = OrderedDict()
    for row_id, word, pron, pos, explanation in cursor.fetchall():
        if not word:
            continue
        key = word.strip()
        if key not in grouped:
            grouped[key] = []
        grouped[key].append((row_id, pron, pos, explanation))

    print(f"Unique words: {len(grouped)}")

    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        f.write('<d:dictionary xmlns="http://www.w3.org/1999/xhtml" '
                'xmlns:d="http://www.apple.com/DTDs/DictionaryService-1.0.rng">\n\n')

        # Front matter
        f.write(f'''<d:entry id="front_back_matter" d:title="لغت‌نامه دهخدا">
  <div class="front-matter">
    <h1>لغت‌نامه</h1>
    <p class="front-info">تألیف علی‌اکبر دهخدا (۱۲۵۸–۱۳۳۴ ه‍.ش. / ۱۸۷۹–۱۹۵۵ م.)</p>

    <h2 class="front-section">نشانه‌های اختصاری</h2>
    <table class="abbr-table">
      <tr><th>نشانه</th><th>مفهوم</th><th>Translation</th></tr>
      <tr><td>ا</td><td>اسم</td><td>Noun</td></tr>
      <tr><td>ا خ</td><td>اسم خاص</td><td>Proper Noun</td></tr>
      <tr><td>ا صوت</td><td>اسم صوت</td><td>Onomatopoeia / Interjection</td></tr>
      <tr><td>ا فعل</td><td>اسم فعل</td><td>Verbal Noun</td></tr>
      <tr><td>ا مرکب</td><td>اسم مرکب</td><td>Compound Noun</td></tr>
      <tr><td>امص</td><td>اسم مصدر</td><td>Verbal Noun (Infinitive-based)</td></tr>
      <tr><td>ج</td><td>جلد</td><td>Volume</td></tr>
      <tr><td>ج</td><td>جمع (پیش از لغت جمع)</td><td>Plural (before a plural word)</td></tr>
      <tr><td>ج...</td><td>جمع... (پیش از لغت مفرد)</td><td>Plural (before a singular word)</td></tr>
      <tr><td>جج</td><td>جمع‌الجمع</td><td>Plural of a plural</td></tr>
      <tr><td>چ</td><td>چاپ</td><td>Edition / Print</td></tr>
      <tr><td>ح</td><td>حاشیه</td><td>Margin / Footnote</td></tr>
      <tr><td>حامص</td><td>حاصل مصدر</td><td>Result of the infinitive</td></tr>
      <tr><td>حبط</td><td>حبیب‌السیر چاپ تهران</td><td>Habib-ol-Siyar (Tehran ed.)</td></tr>
      <tr><td>حفان</td><td>حاشیه فرهنگ اسدی نخجوانی</td><td>Notes on Asadi Nakhjavani's Dict.</td></tr>
      <tr><td>رض</td><td>رضی‌الله عنه</td><td>May Allah be pleased with him</td></tr>
      <tr><td>ره</td><td>رحمةالله علیه</td><td>May Allah's mercy be upon him</td></tr>
      <tr><td>س</td><td>سطر</td><td>Line</td></tr>
      <tr><td>(س)</td><td>سلام‌الله علیه (علیها)</td><td>Peace be upon him/her</td></tr>
      <tr><td>ص</td><td>صفحه (پیش از عدد)</td><td>Page (before a number)</td></tr>
      <tr><td>ص</td><td>صفت</td><td>Adjective</td></tr>
      <tr><td>(ص)</td><td>صلی‌الله علیه وآله وسلّم</td><td>Peace and blessings upon him</td></tr>
      <tr><td>صص</td><td>صفحات</td><td>Pages</td></tr>
      <tr><td>ص نسبی</td><td>صفت نسبی</td><td>Relative Adjective</td></tr>
      <tr><td>ظ</td><td>ظاهراً</td><td>Apparently</td></tr>
      <tr><td>ع</td><td>عربی</td><td>Arabic</td></tr>
      <tr><td>(ع)</td><td>علیه‌السلام</td><td>Peace be upon him</td></tr>
      <tr><td>فان</td><td>فرهنگ اسدی نخجوانی</td><td>Asadi Nakhjavani Dictionary</td></tr>
      <tr><td>ق</td><td>قید</td><td>Adverb</td></tr>
      <tr><td>ق.م.</td><td>قبل از میلاد</td><td>Before Christ (B.C.)</td></tr>
      <tr><td>م</td><td>میلادی</td><td>Gregorian Calendar (A.D.)</td></tr>
      <tr><td>مص</td><td>مصدر</td><td>Infinitive</td></tr>
      <tr><td>مص مرکب</td><td>مصدر مرکب</td><td>Compound Infinitive</td></tr>
      <tr><td>ن تف</td><td>نعت تفضیلی</td><td>Comparative/Superlative Adj.</td></tr>
      <tr><td>نف</td><td>نعت فاعلی</td><td>Active Participle</td></tr>
      <tr><td>نل</td><td>نسخه بدل</td><td>Variant manuscript reading</td></tr>
      <tr><td>ن مف</td><td>نعت مفعولی</td><td>Passive Participle</td></tr>
      <tr><td>هـ. ش.</td><td>هجری شمسی</td><td>Solar Hijri (Iranian Calendar)</td></tr>
      <tr><td>هـ. ق.</td><td>هجری قمری</td><td>Lunar Hijri (Islamic Calendar)</td></tr>
    </table>

    <h2 class="front-section">حقوق و مجوز</h2>
    <p class="front-info">
      متن لغت‌نامه اثر علی‌اکبر دهخدا (درگذشت ۱۳۳۴ ه‍.ش.) است و در حوزهٔ
      عمومی قرار دارد.
    </p>
    <p class="front-info">
      بسته‌بندی دیجیتال، برنامهٔ تبدیل، شیوه‌نامه و پایگاه دادهٔ همراه
      این پروژه، کار عباس موسوی است و تحت مجوز MIT منتشر شده است.
    </p>
    <p class="front-info" dir="ltr" style="text-align:left">
      The text of Dehkhoda's dictionary is the work of Ali-Akbar Dehkhoda
      (d. 1955) and is in the public domain. The digital packaging,
      converter, stylesheet, and accompanying database of this project
      are © 2026 Abbas Mousavi, released under the MIT License.
    </p>
  </div>
</d:entry>

''')

        count = 0
        for word, rows in grouped.items():
            first_id = rows[0][0]
            entry_id = f"w_{first_id}"
            title = escape_xml(word)

            f.write(f'<d:entry id="{entry_id}" d:title="{title}">\n')
            f.write(f'  <d:index d:value="{title}"/>\n')
            f.write(f'  <h1>{title}</h1>\n')

            if len(rows) == 1:
                # Single entry — no numbering
                _, pron, pos, explanation = rows[0]
                f.write(format_single_row(pron, pos, explanation))
                f.write('\n')
            else:
                # Multiple entries — numbered sections
                for i, (row_id, pron, pos, explanation) in enumerate(rows, 1):
                    f.write(format_single_row(pron, pos, explanation, heading_num=i, word=title))
                    f.write('\n')

            f.write('</d:entry>\n\n')
            count += 1
            if count % 50000 == 0:
                print(f"  Processed {count:,} / {len(grouped):,} entries...")

        f.write('</d:dictionary>\n')

    conn.close()
    print(f"Done! Wrote {count:,} entries to {OUTPUT_PATH}")
    file_size = os.path.getsize(OUTPUT_PATH)
    print(f"Output file size: {file_size / (1024*1024):.1f} MB")


if __name__ == '__main__':
    main()
