"""Integrity checks for the native files of the Maple logo project."""
import re
import xml.etree.ElementTree as ET

SVG = {
    'maple-book-starter.svg': (64, 64),
    'maple-versions.svg': (720, 423),
    'maple-avatar.svg': (256, 256),
    'maple-sign.svg': (272, 72),
    'maple-stamp.svg': (256, 256),
}
PNG = {'maple-avatar.png', 'maple-stamp.png'}
BOOK = {'M8 18L29 24V47L8 41Z', 'M56 18L35 24V47L56 41Z'}
NS = '{http://www.w3.org/2000/svg}'

def validate_asset(name, data, check_text):
    if name in PNG:
        # The same bounded PNG structure checks, with this project's dimensions.
        from struct import unpack_from
        from zlib import crc32
        assert 33 < len(data) < 40000 and data[:8] == b'\x89PNG\r\n\x1a\n'
        assert unpack_from('>II', data, 16) == (256, 256) and data[24:26] == b'\x08\x06'
        pos, types = 8, []
        while pos < len(data):
            size, kind = unpack_from('>I4s', data, pos)
            end = pos + 8 + size
            assert end + 4 <= len(data)
            assert crc32(data[pos+4:end]) == unpack_from('>I', data, end)[0]
            types.append(kind)
            pos = end + 4
        assert types[0] == b'IHDR' and types[-1] == b'IEND' and types.count(b'IEND') == 1 and b'IDAT' in types
        return
    assert name in SVG and len(data) < 10000
    check_text(name, data)
    assert not re.search(br'<!|<\?', data)
    root = ET.fromstring(data)
    w, h = SVG[name]
    assert root.tag == NS+'svg'
    assert [root.get(k) for k in ('width', 'height', 'viewBox')] == [str(w), str(h), f'0 0 {w} {h}']
    for el in root.iter():
        assert el.tag in {NS+tag for tag in ('svg','title','g','rect','circle','path','text')}
        assert not any(key.startswith('on') or 'href' in key or key in ('style','src') for key in el.attrib)
        assert not any(re.search(r'url\s*\(', value, re.I) for value in el.attrib.values())
    assert {el.get('d') for el in root.iter(NS+'path')} == BOOK
    if name in {'maple-avatar.svg', 'maple-stamp.svg'}:
        assert not list(root.iter(NS+'text'))
    if name == 'maple-sign.svg':
        assert [x.text for x in root.iter(NS+'text')] == ['КЛЁН']

def validate_archive(z, check_text):
    names = SVG.keys() | PNG
    assert set(z.namelist()) == {'README.md', *('solution/'+n for n in names)}
    check_text('README.md', z.read('README.md'))
    for name in names:
        key = 'solution/'+name
        assert z.getinfo(key).file_size < 40000
        validate_asset(name, z.read(key), check_text)
