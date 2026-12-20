"""Integrity checks for the native files of one sticker project."""
import re
import struct
import xml.etree.ElementTree as ET
import zlib

STATES=('ready','pause','help','redo')
SVG={'space-shift-starter.svg':512,'space-shift-example.svg':1024}
PNG={'preview-64-gray.png':(272,64),**{f'sticker-{state}.png':(512,512) for state in STATES}}

def validate_asset(name, data, check_text):
    if name in SVG:
        check_text(name,data)
        assert len(data)<10000
        root=ET.fromstring(data)
        size=SVG[name]
        assert [root.get(k) for k in ('width','height','viewBox')]==[str(size),str(size),f'0 0 {size} {size}']
        seen=set()
        for el in root.iter():
            assert el.tag in {'{http://www.w3.org/2000/svg}'+t for t in ('svg','title','g','rect','circle','path')}
            assert not any(key.startswith('on') or 'href' in key or key in ('style','src') for key in el.attrib)
            assert not any(re.search(r'url\s*\(',value,re.I) for value in el.attrib.values())
            if i:=el.get('id'):
                assert i not in seen
                seen.add(i)
        assert {k for k in seen if k.startswith('sticker-')}==({f'sticker-{x}' for x in STATES} if size==1024 else set())
        assert not any('icon-' in k for k in seen) if size==512 else all(f'{x}-icon-{x}' in seen for x in STATES)
        return
    assert name in PNG and 33<len(data)<40000 and data[:8]==b'\x89PNG\r\n\x1a\n'
    assert struct.unpack('>II',data[16:24])==PNG[name]
    if name.startswith('sticker-'):
        assert data[24:26] == b'\x08\x06'  # 8-bit RGBA
    pos=8
    types=[]
    while pos<len(data):
        size,flag=struct.unpack_from('>I4s',data,pos)
        assert pos+12+size<=len(data)
        body=data[pos+4:pos+8+size]
        assert zlib.crc32(body)==struct.unpack_from('>I',data,pos+8+size)[0]
        types.append(flag)
        pos+=12+size
    assert types[0]==b'IHDR' and types[-1]==b'IEND' and types.count(b'IEND')==1 and b'IDAT' in types

def validate_archive(z,check_text):
    assert set(z.namelist())=={'README.md',*('solution/'+n for n in (SVG.keys()|PNG.keys()))}
    check_text('README.md',z.read('README.md'))
    for member in z.infolist():
        if member.filename!='README.md':
            assert member.file_size<40000
            validate_asset(member.filename.removeprefix('solution/'),z.read(member),check_text)
