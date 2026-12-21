"""Integrity checks for the cassette poster's editable files and export."""
import re
import struct
import xml.etree.ElementTree as ET
import zlib

SVG={'cassette-poster-starter.svg':(480,640),'cassette-poster-sketches.svg':(544,423),'cassette-poster-example.svg':(480,640)}
PNG='cassette-poster-example.png'
NOTES='cassette-poster-notes.md'
NS='{http://www.w3.org/2000/svg}'

def validate_asset(name, data, check_text):
    if name==PNG:
        assert 33<len(data)<40000 and data[:8]==b'\x89PNG\r\n\x1a\n'
        assert struct.unpack_from('>II',data,16)==(480,640) and data[24:26]==b'\x08\x06'
        pos, types=8,[]
        while pos<len(data):
            size,kind=struct.unpack_from('>I4s',data,pos)
            end=pos+8+size
            assert end+4<=len(data)
            assert zlib.crc32(data[pos+4:end])==struct.unpack_from('>I',data,end)[0]
            types.append(kind)
            pos=end+4
        assert types[0]==b'IHDR' and types[-1]==b'IEND' and types.count(b'IEND')==1 and b'IDAT' in types
        return
    assert name in SVG and len(data)<10000
    check_text(name,data)
    assert not re.search(br'<!|<\?',data)
    root=ET.fromstring(data)
    w,h=SVG[name]
    assert root.tag==NS+'svg'
    assert [root.get(k) for k in ('width','height','viewBox')]==[str(w),str(h),f'0 0 {w} {h}']
    ids=set()
    for el in root.iter():
        assert el.tag in {NS+tag for tag in ('svg','title','g','rect','circle','line','text')}
        assert not any(key.startswith('on') or 'href' in key or key in ('style','src') for key in el.attrib)
        assert not any(re.search(r'url\s*\(',value,re.I) for value in el.attrib.values())
        if key:=el.get('id'):
            assert key not in ids
            ids.add(key)
    words=[e.text for e in root.iter(NS+'text')]
    if name=='cassette-poster-starter.svg':
        assert not words and len(list(root.iter(NS+'circle')))==2 and len(list(root.iter(NS+'line')))==1
    elif name=='cassette-poster-sketches.svg':
        assert len(words)==2 and len(list(root.iter(NS+'circle')))==4 and ids=={'motif','motif-b'}
    else:
        assert 'Ночь тихих' in words and 'игр' in words and '24 января' in words and '18:00  ·  зал 2' in words

def validate_archive(z,check_text):
    names=SVG.keys()|{PNG}
    assert set(z.namelist())=={'README.md','solution/'+NOTES,*('solution/'+n for n in names)}
    check_text('README.md',z.read('README.md'))
    assert z.getinfo('solution/'+NOTES).file_size<10000
    check_text(NOTES,z.read('solution/'+NOTES))
    for name in names:
        key='solution/'+name
        assert z.getinfo(key).file_size<40000
        validate_asset(name,z.read(key),check_text)
