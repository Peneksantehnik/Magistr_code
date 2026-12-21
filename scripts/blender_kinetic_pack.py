"""Validate the approved native Blender dynamics project."""
import hashlib
import struct
import zlib

BLEND = {'kinetic-starter.blend': '3c2f5682fc73f55609293774b88c5a135903dfbfe5cc9e4a669af315f1183b9d', 'kinetic-example.blend': '4ca2f037a5f4903122fb9539810d4a677f653f7ae8c96a8cc4604b056581c96e'}
PNG = {'kinetic-001.png': (720, 480), 'kinetic-093.png': (720, 480), 'kinetic-145.png': (720, 480), 'kinetic-preview.png': (960, 248)}
NOTES = ('guide.md', 'observations.html')
APPROVED_HTML = '68a5a8df013f1c54cf4adb435bc6a46e2309cc5c146dba6bf7cd4d4f512a6739'

def validate_asset(name, data, check_text):
    if name in BLEND:
        assert 32<len(data)<230000 and data[:4]==b'\x28\xb5\x2f\xfd' and b'BLENDER-v403' in data[:32]
        assert hashlib.sha256(data).hexdigest()==BLEND[name]
        return
    if name in NOTES:
        assert len(data)<5000
        check_text(name,data)
        if name.endswith('.html'):
            assert hashlib.sha256(data).hexdigest()==APPROVED_HTML
        return
    assert name in PNG and 33<len(data)<220000 and data[:8]==b'\x89PNG\r\n\x1a\n'
    assert struct.unpack_from('>II',data,16)==PNG[name] and data[24:26]==b'\x08\x03'
    pos, types=8,[]
    while pos<len(data):
        size,kind=struct.unpack_from('>I4s',data,pos)
        end=pos+8+size
        assert end+4<=len(data)
        assert zlib.crc32(data[pos+4:end])==struct.unpack_from('>I',data,end)[0]
        types.append(kind);pos=end+4
    assert types[0]==b'IHDR' and types[-1]==b'IEND' and types.count(b'IEND')==1 and b'IDAT' in types and b'PLTE' in types

def validate_archive(z,check_text):
    names=BLEND.keys()|PNG.keys()|set(NOTES)
    assert set(z.namelist())=={'README.md',*('solution/'+n for n in names)}
    check_text('README.md',z.read('README.md'))
    for name in names:
        key='solution/'+name
        assert z.getinfo(key).file_size<230000
        validate_asset(name,z.read(key),check_text)
