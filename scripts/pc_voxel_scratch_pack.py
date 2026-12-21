"""Restrict native VOX/SB3 packs and matching PNGs to reviewed local assets."""
import hashlib
import io
import json
import re
import struct
import zipfile
import zlib

ASSETS={'pc-03/11': {'station-base.vox': 'e55d1b351d60425be31b9e015ea3064a295197b5723c6697b36990133f993b78', 'station-sign.vox': '7ec6f909e02769c748c5fab7e4dcb162b1d7b1ef2291cb76c467c976b45655ed', 'station-views.png': '68ca4f4870a09a6acd1b675e994a1bc17835d582c93826a719cd9f63953adbc0', 'station-guide.md': '385a40998193321442f3a0613de4d9745c2aa5477fd9c7d949a1c4424b16b79d'}, 'pc-03/12': {'kiosk-v1.vox': '8c5cfd4463e260a58cc126f80d081ec5627adf434d9fd2ba91d206c7f409a105', 'kiosk-v2.vox': '0f8ee34b5080920551984821653c2eb215160ed6c561edac793da7f4eca5480b', 'kiosk-before-after.png': 'ff653ebda79ad29a9a23999b8ec8b3577339d318369f23d2411948eb3f8d8d94', 'kiosk-guide.md': 'faf176c4cc60ef860fff00daf9a0df61bc0ae00c4d96c2161d4efc9aaac735a6'}, 'pc-03/13': {'postal-starter.sb3': '9510c21d37c2ed0f35921364ddb0f14ad68de19c477aa6e0c6d754aae2be6d0a', 'postal-station.sb3': 'ca0cfc1e1a2a416b4f3ddbee6ca54dc8d9963605cb9d32cffca720dd48ae8d73', 'postal-guide.md': '0e641d9c09ad7f0bb707c1573d2d858e27be1e349b870ed0a3a0fa6dac206376'}, 'pc-03/14': {'pixel-signal-starter.sb3': '4ad92113e7636c082f9da3c6d130b1b241b7c2d146a3f0f95db82fdfb4e6cbd0', 'pixel-signal.sb3': 'b6af717c108e8f672b65705dfc109fe3f50630756906ebc3dfada3ad190d6b33', 'signal-1.png': '02fe85b9623fd974a42ae179f267866f451f58ffb93e9170a2ba8d08d25afe74', 'signal-2.png': 'c68f72894b5ec00827b887b49301454bda7e93518c968ad3654ba795f5330b2d', 'signal-3.png': '8daaffc42226b8496dbb59f42ca7ccb5e5be92407cb1e59d71ad1ae249b70165', 'pixel-guide.md': '613a77ae65486dfd5cdac7591111364b70aa50daaf7708686ca859f87301f839'}}
LEGACY={'pc-03/11': '4ba5dd254d74142920b256da840115a3c61ba28a2cd285cccd54d557e2183f90', 'pc-03/12': '0bf455f3aec8ae182f56fdc5608d75c3b6a8b7d06156e8e075d4d9119133b6b0', 'pc-03/13': '47f6a630125696d92f56f8dae5cca05016cd1b8819a2442a8b4c94c4104e06a5', 'pc-03/14': '0f16909158186e848a3143b57e2e8d28b0ce39996e6ba16bff66fba879b06c92'}
VOX={'station-base.vox':15,'station-sign.vox':28,'kiosk-v1.vox':21,'kiosk-v2.vox':38}
PNG={'station-views.png':(872,380),'kiosk-before-after.png':(872,380),'signal-1.png':(16,16),'signal-2.png':(16,16),'signal-3.png':(16,16)}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def validate_png(data,dims):
    assert data[:8]==b'\x89PNG\r\n\x1a\n'
    assert struct.unpack_from('>II',data,16)==dims
    pos, types=8,[]
    while pos<len(data):
        size,kind=struct.unpack_from('>I4s',data,pos)
        end=pos+8+size
        assert end+4<=len(data)
        assert zlib.crc32(data[pos+4:end])==struct.unpack_from('>I',data,end)[0]
        types.append(kind);pos=end+4
    assert types[0]==b'IHDR' and types[-1]==b'IEND' and types.count(b'IEND')==1 and b'IDAT' in types

def validate_asset(folder,name,data,check_text):
    assert 20<len(data)<230000 and sha(data)==ASSETS[folder][name]
    if name in PNG:
        validate_png(data,PNG[name])
        return
    if name in VOX:
        assert data[:12]==b'VOX \x96\x00\x00\x00MAIN' and data[20:24]==b'SIZE' and data[44:48]==b'XYZI'
        assert struct.unpack_from('<III',data,32)==(8,8,8)
        n=VOX[name];assert struct.unpack_from('<I',data,56)[0]==n
        points=[tuple(data[i:i+4]) for i in range(60,60+n*4,4)]
        assert len({p[:3] for p in points})==n and all(max(x,y,z)<8 and 1<=c<=8 for x,y,z,c in points)
        assert data[60+n*4:64+n*4]==b'RGBA' and len(data)==60+n*4+12+1024
        return
    if name.endswith('.sb3'):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            assert z.testzip() is None and len(z.namelist()) in (5,6)
            assert all(i.file_size<50000 for i in z.infolist())
            proj=json.loads(z.read('project.json'))
            assert not proj['extensions'] and len(proj['targets']) in (2,5) and proj['targets'][0]['isStage']
            assert all(not t['sounds'] and len(t['blocks'])<200 for t in proj['targets'])
            members={a['md5ext'] for t in proj['targets'] for a in t['costumes']}
            assert set(z.namelist())==members|{'project.json'}
            for p in members:
                assert re.fullmatch(r'[0-9a-f]{32}\.(svg|png)',p)
                asset=z.read(p)
                assert hashlib.md5(asset).hexdigest()==p[:32]
                if p.endswith('.png'):validate_png(asset,(16,16))
                else: assert b'<svg' in asset and b'<script' not in asset and b'<image' not in asset
        return
    assert name.endswith('-guide.md')
    check_text(name,data)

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
