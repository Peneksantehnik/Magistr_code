"""Validate the approved native Blender panel exercises."""
import hashlib
import struct
import zlib

BLEND = {'switch-panel-starter.blend': '1ae45c9f0a6810fbce0d3d7d3c351fc216cd70a623dbda0776555e73670cd7e6', 'switch-panel-example.blend': 'b8a47e36b4697f4af56e90ee4a5855cf3156f1f19f0b041d3a6ad41072994de2', 'switch-render-scene.blend': '59dec6ccc780a3fdeb5f4c0863087f3a10e5b776ce72b1f31d25359847cb148b'}
PNG = {"panel-gallery.png": (800,800), "panel-close.png": (800,450)}
NOTES = "guide.md"
PACKS = {'design-05/25': ['switch-panel-starter.blend', 'switch-panel-example.blend'], 'design-06/26': ['switch-render-scene.blend', 'panel-gallery.png', 'panel-close.png']}

def validate_asset(name, data, check_text):
    if name in BLEND:
        assert 32<len(data)<230000 and data[:4]==b'\x28\xb5\x2f\xfd' and b'BLENDER-v403' in data[:32]
        assert hashlib.sha256(data).hexdigest()==BLEND[name]
        return
    if name==NOTES:
        assert len(data)<5000
        check_text(name,data)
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

def validate_archive(folder,z,check_text):
    names=PACKS[folder]+[NOTES]
    assert set(z.namelist())=={'README.md',*('solution/'+n for n in names)}
    check_text('README.md',z.read('README.md'))
    for name in names:
        key='solution/'+name
        assert z.getinfo(key).file_size<230000
        validate_asset(name,z.read(key),check_text)
