from pathlib import Path
from csv import DictReader
from datetime import datetime, timezone


def utc_datetime(value):
    value = value.strip()
    # Python 3.10 does not accept a trailing Z in fromisoformat.
    if value.endswith('Z'):
        value = value[:-1] + '+00:00'
    if 'T' not in value:
        raise ValueError('Ожидается дата и время: 2026-01-15T12:00+06:00')
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def stamp(dt):
    return dt.isoformat(timespec='seconds').replace('-', '').replace(':', '').replace('+0000', 'Z')


def escape(text):
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    return text.replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')


def fold(line):
    # A continuation begins with a space; it counts towards the 75-byte limit.
    parts, part, width = [], '', 0
    for ch in line:
        size = len(ch.encode('utf-8'))
        if width + size > 75:
            parts.append(part)
            part, width = ' ', 1
        part += ch
        width += size
    return '\r\n'.join(parts + [part])


def main():
    directory = Path(__file__).resolve().parent
    content = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Magistr Code//Training//EN']
    with (directory / 'classes.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = DictReader(f)
        if not {'title', 'start', 'end'}.issubset(rows.fieldnames or []):
            raise ValueError('Нужны столбцы title, start, end')
        for number, row in enumerate(rows, 1):
            try:
                start, end = [utc_datetime(row[key] or '') for key in ('start', 'end')]
                if start.replace(microsecond=0) >= end.replace(microsecond=0):
                    raise ValueError('конец должен быть позже начала')
                title = (row['title'] or '').strip()
                if not title:
                    raise ValueError('нужно название события')
            except (ValueError, OverflowError) as error:
                raise ValueError(f'Событие {number}: {error}') from None
            content += ['BEGIN:VEVENT', f'UID:sample-{number - 1}@example.invalid',
                        'DTSTAMP:20260101T000000Z', f'DTSTART:{stamp(start)}',
                        f'DTEND:{stamp(end)}', f'SUMMARY:{escape(title)}', 'END:VEVENT']
    content += ['END:VCALENDAR']
    result = '\r\n'.join(map(fold, content)) + '\r\n'
    (directory / 'lesson.ics').write_bytes(result.encode('utf-8'))
    print(content.count('BEGIN:VEVENT'), 'события')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(f'Файл не создан: {error}') from None
