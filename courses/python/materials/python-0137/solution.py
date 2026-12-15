from pathlib import Path
from csv import DictReader
from datetime import datetime
def stamp(s):
    return datetime.fromisoformat(s).strftime('%Y%m%dT%H%M%SZ')
content=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Magistr Code//Training//EN']
with Path('classes.csv').open(encoding='utf-8',newline='') as f:
    for i,row in enumerate(DictReader(f)):
        start,end=stamp(row['start']),stamp(row['end'])
        if start>=end:raise ValueError('Проверьте время')
        name=row['title'].replace('\\','\\\\').replace(';','\\;').replace(',','\\,').replace('\n','\\n').replace('\r','')
        content+=['BEGIN:VEVENT',f'UID:sample-{i}@example.invalid','DTSTAMP:20260101T000000Z',f'DTSTART:{start}',f'DTEND:{end}',f'SUMMARY:{name}','END:VEVENT']
content+=['END:VCALENDAR']
Path('lesson.ics').write_bytes(('\r\n'.join(content)+'\r\n').encode('utf8'))
print(content.count('BEGIN:VEVENT'),'события')
