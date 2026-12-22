"""Whitelist for the two additions; accepts no active SVG content."""
from xml.etree import ElementTree as ET
import hashlib

OLD = {
    8: {'README.md':'4f3861105742370c276493342cff2c315788b7aa064d6f3f16a33251e2422979',
        'solution/Карточка-и-журнал.txt':'948590634826321fa51c3ac1f08a1f48c137783899e9f91d17f79da1b9d834d1'},
    41: {'README.md':'e86e8789156af8c1f5d08f59f0dcf8a9de0440c12e75ae677965b69a08c1aad8',
         'solution/Журнал-теста.txt':'320b3cd09015114872965cfdefcc8863826469257506e7a2088fe2708e914898'},
}
NEW = {
    8: ('museum-card.txt','museum-edit-log.txt'),
    41: ('mediatheque-paper-starter.svg','mediatheque-paper-example.svg'),
}
def validate_asset(n, name, data, check_text):
    assert name in NEW[n] and 0 < len(data) < 40000
    check_text(name,data)
    if n==8:
        heading,_,rest=data.decode().partition('\n')
        if name=='museum-card.txt':
            assert heading=='Комната маяка' and '11:00' in rest and 'зале 2' in rest and '150' not in rest
        else:
            assert heading.startswith('Журнал правок') and all(s in rest for s in ('Запрос 1:', 'Запрос 2:', '10:00 → 11:00', 'зал 3 → зал 2', 'подтвердить нельзя'))
        return
    assert b'<!' not in data and b'<?' not in data
    svg='{http://www.w3.org/2000/svg}'
    e=ET.fromstring(data)
    assert e.tag==svg+'svg' and [e.get(x) for x in ('width','height','viewBox')]==['297mm','210mm','0 0 1188 840']
    attrs={'width','height','viewBox','role','aria-labelledby','id','x','y','fill','stroke','stroke-width','rx','font-family','font-size','font-weight'}
    assert all(x.tag in {svg+t for t in ('svg','g','title','desc','rect','text')} and set(x.attrib)<=attrs and all('url(' not in v.lower() for v in x.attrib.values()) for x in e.iter())
    assert [g.get('id') for g in e.findall(svg+'g')]==[f'screen-{i}' for i in range(1,7)]
    if name.endswith('-example.svg'):
        body=' '.join(e.itertext())
        assert all(t in body for t in ('Полка А1','Полка А3','Полка Б2','Назад сохраняет фильтр','Выдана: сейчас взять нельзя'))

def validate_archive(n,z,check_text):
    expected=set(OLD[n])|{'solution/'+x for x in NEW[n]}
    assert len(z.namelist())==len(expected) and set(z.namelist())==expected and z.testzip() is None
    for name,digest in OLD[n].items():
        assert hashlib.sha256(z.read(name)).hexdigest()==digest
    for name in NEW[n]:
        validate_asset(n,name,z.read('solution/'+name),check_text)
