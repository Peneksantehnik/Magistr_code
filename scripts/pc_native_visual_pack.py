"""Limit these PC project archives to exact local drafts and bounded native formats."""
import hashlib
import re
import struct
import zlib
from xml.etree import ElementTree as ET

ASSETS={'pc-05/21': {'class-signs-starter.svg': 'e4fdc80559a2d84ef1445908a0aff19db160d7d149d9830b34154d8818823a6a', 'class-signs-example.svg': 'd7d3637181dfda09633c385baf04cbf20b7fb43f1d5438f8d8e10afed54b6683', 'class-signs-example.png': '2e96977a2840efd8b100a145a4665156d701b0c0f12ed2f7f9052657f4f676e6', 'class-signs-guide.md': '05fb3fc5941b0ef58dc09974f38547340850747f60de0e246769dc1686d2d78e'}, 'pc-11/51': {'book-exchange-starter.blend': '4bb782fedbffe5ebae25fbe7f856eee81c593b4cd5d099520cfd77855f092b35', 'book-exchange-example.blend': 'b7a5f495c41753e9b4bd33ea6747c3fd558b0d79a1bf2427dad1b1a815862b5f', 'book-exchange-front.svg': 'd1566eb366dec27be0e1fa797edbc69398711807aee36148322bacd1cef29930', 'book-exchange-top.svg': '2844e47969bcf1af5e54c4dc7fa3a343832a49b1033ac07e823dcde5b0b25c7c', 'book-exchange-guide.md': 'f93c5b3c96f3cc4dbfbad550d6ef006621460fc0de568080df0713b4353e6e1a'}, 'pc-11/52': {'mini-station-starter.blend': '37d39349845b5d0706777430d75ac541bcab2fde97015a9678982a3ecb090041', 'mini-station-example.blend': '561f493fed4ebd605bc1b70a6519c79c1bbeea28f05c52abb38b2a42cccfa314', 'mini-station.png': '1701db845a1e6a0f4d67c08f829c7099cd780a45fa9c6bfcc72b96f666c70680', 'mini-station-guide.md': '9cac0cebe196db49251843922761c77c17a3905df8afc4e7866994aefea69dfa'}}
LEGACY={'pc-05/21': 'e86802874318ce1674a2032e2cceae974a12072fb465b3d2be827c7f8500d5f4', 'pc-11/51': '178773527f917101eeac20d0963003be50d6a3b0b9cf111db31ed86152e2f882', 'pc-11/52': '342bca8a6ac83c437e86998d0654af2340ca009a24df8dde43c455de88a0c7ae'}
PNG={'class-signs-example.png':(480,280),'mini-station.png':(720,720)}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def validate_asset(folder,name,data,check_text):
    assert 20<len(data)<230000 and sha(data)==ASSETS[folder][name]
    if name.endswith('.blend'):
        assert data[:4]==b'\x28\xb5\x2f\xfd' and b'BLENDER-v403' in data[:32]
        return
    if name.endswith('.png'):
        assert data[:8]==b'\x89PNG\r\n\x1a\n'
        assert struct.unpack_from('>II',data,16)==PNG[name]
        pos, types=8,[]
        while pos<len(data):
            size,kind=struct.unpack_from('>I4s',data,pos)
            end=pos+8+size
            assert end+4<=len(data)
            assert zlib.crc32(data[pos+4:end])==struct.unpack_from('>I',data,end)[0]
            types.append(kind);pos=end+4
        assert types[0]==b'IHDR' and types[-1]==b'IEND' and types.count(b'IEND')==1 and b'IDAT' in types
        return
    check_text(name,data)
    if name.endswith('.svg'):
        e=ET.fromstring(data)
        assert e.tag=='{http://www.w3.org/2000/svg}svg'
        assert e.get('viewBox')==('0 0 480 280' if folder=='pc-05/21' else '0 0 624 460')
        for n in e.iter():
            assert n.tag.split('}')[-1] in {'svg','title','rect','circle','line','g','path','polyline','text'}
            assert not any(key.startswith('on') or 'href' in key or key in {'style','src'} for key in n.attrib)
            assert not any(re.search(r'url\s*\(',v,re.I) for v in n.attrib.values())
    else:
        assert name.endswith('-guide.md')

def validate_archive(folder,z,check_text):
    expected=ASSETS[folder]
    assert set(z.namelist())=={'README.md',*('solution/'+k for k in expected)}
    assert sha(z.read('README.md'))==LEGACY[folder]
    check_text('README.md',z.read('README.md'))
    assert z.testzip() is None
    for name in expected:
        p='solution/'+name
        assert z.getinfo(p).file_size<230000
        validate_asset(folder,name,z.read(p),check_text)
