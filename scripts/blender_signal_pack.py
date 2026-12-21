"""Exact Blender scenes plus bounded image and archive checks."""
import hashlib
import struct
import zlib

BLEND = {'signal-shader-starter.blend': 'f964e5cd0a23bc32abbb522dc96da95d0af09806f910415da4cc9410579ab7a1', 'signal-shader-example.blend': '5440372ba64459bf7a5a0871c903c96dcdf443fcb4d004b577a0db14c3f7e5f1'}
PNG = {'signal-comparison.png': (584,298), 'signal-off-preview.png': (560,480), 'signal-on-preview.png': (560,480)}
NOTES = 'signal-readme.md'

def validate_asset(name, data, check_text):
    if name in BLEND:
        assert 32<len(data)<230000 and data[:4]==b'\x28\xb5\x2f\xfd' and b'BLENDER-v403' in data[:32]
        assert hashlib.sha256(data).hexdigest()==BLEND[name]
        return
    if name==NOTES:
        assert len(data)<5000
        check_text(name,data)
        return
    assert name in PNG and 33<len(data)<140000 and data[:8]==b'\x89PNG\r\n\x1a\n'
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
    names=BLEND.keys()|PNG.keys()|{NOTES}
    assert set(z.namelist())=={'README.md',*('solution/'+n for n in names)}
    check_text('README.md',z.read('README.md'))
    for name in names:
        key='solution/'+name
        assert z.getinfo(key).file_size<230000
        validate_asset(name,z.read(key),check_text)
