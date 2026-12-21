"""Integrity checks for the native files of two design storyboard projects."""
import re
import struct
import xml.etree.ElementTree as ET
import zlib

FRAMES=('01-cover','02-size','03-sections','04-material','05-contents')
SVG={
    9:{'honeycomb-card-starter.svg':(1872,480),'honeycomb-card-examples.svg':(1872,480),
       **{k+'.svg':(360,480) for k in FRAMES}},
    10:{'forms-sketches.svg':(780,562),**{f'forms-{k}.svg':(360,480) for k in ('sketch-a','sketch-b','poster-example')}}
}
PNG={
    9:{'honeycomb-card-preview.png':(928,256,3),**{k+'.png':(360,480,6) for k in FRAMES}},
    10:{'forms-poster-example.png':(360,480,6)}
}
LOG='forms-decision-log.txt'
NS='{http://www.w3.org/2000/svg}'

def validate_asset(lesson,name,data,check_text):
    if name in PNG[lesson]:
        w,h,color=PNG[lesson][name]
        assert 33<len(data)<40000 and data[:8]==b'\x89PNG\r\n\x1a\n'
        assert struct.unpack_from('>II',data,16)==(w,h) and data[24:26]==bytes((8,color))
        pos, types=8,[]
        while pos<len(data):
            size,kind=struct.unpack_from('>I4s',data,pos)
            end=pos+8+size
            assert end+4<=len(data)
            assert zlib.crc32(data[pos+4:end])==struct.unpack_from('>I',data,end)[0]
            types.append(kind);pos=end+4
        assert types[0]==b'IHDR' and types[-1]==b'IEND' and types.count(b'IEND')==1 and b'IDAT' in types
        assert (b'PLTE' in types)==(color==3)
        return
    check_text(name,data)
    if lesson==10 and name==LOG:
        lines=data.decode().splitlines()
        assert len(lines)==5 and all(line.startswith(f'{i}. ') for i,line in enumerate(lines,1))
        assert 'Режим: офлайн' in lines[-1]
        return
    assert name in SVG[lesson] and len(data)<20000 and not re.search(br'<!|<\?',data)
    root=ET.fromstring(data); w,h=SVG[lesson][name]
    assert root.tag==NS+'svg'
    assert [root.get(k) for k in ('width','height','viewBox')]==[str(w),str(h),f'0 0 {w} {h}']
    for el in root.iter():
        assert el.tag in {NS+k for k in ('svg','title','g','rect','circle','line','path','text')}
        assert not any(key.startswith('on') or 'href' in key or key in ('style','src') for key in el.attrib)
        assert not any(re.search(r'url\s*\(',value,re.I) for value in el.attrib.values())
    words={x.text for x in root.iter(NS+'text')}
    dims={'18 см','12 см','7 см'}
    if name=='honeycomb-card-starter.svg':
        assert len(root.findall(NS+'g'))==5
        assert sum(x.get('stroke-dasharray')=='6 6' for x in root.iter(NS+'rect'))==5
    elif name in ('honeycomb-card-examples.svg','02-size.svg'):
        assert dims<=words
    if name=='forms-poster-example.svg':
        assert {'Выставка','форм','15 февраля','14:30  ·  зал 3'}<=words
        assert not ({'16 февраля','300 ₽'}&words)
    elif name in ('forms-sketch-b.svg','forms-sketches.svg'):
        assert {'16 февраля','300 ₽'}<=words

def validate_archive(lesson,z,check_text):
    names=SVG[lesson].keys()|PNG[lesson].keys()|({LOG} if lesson==10 else set())
    assert set(z.namelist())=={'README.md',*('solution/'+n for n in names)}
    check_text('README.md',z.read('README.md'))
    for name in names:
        key='solution/'+name
        assert z.getinfo(key).file_size<40000
        validate_asset(lesson,name,z.read(key),check_text)
