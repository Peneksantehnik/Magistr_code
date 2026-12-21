"""Restrict native PC handoff worksheets, images, and their bundled demos."""
import hashlib
import re
import struct
import zlib
from xml.etree import ElementTree as ET

ASSETS={'pc-03/15': {'state-code-starter.txt': '03b4005227daca0e8aec8c32a31424668dfca412c1c1860d6afa9aa2324505d1', 'state-code-example.txt': 'a3b32fd31757dae229c68d69787a9bd189dcbfec6edc48bc9901ccbf0fa2f030', 'dispatcher-guide.md': '56029685a656dd32722e0b64b22137ea42828c857b5e7fe3065a711802a5ce7e'}, 'pc-04/16': {'museum-cards-starter.txt': '7ef0f7b9a6dc05acbe4b379ed1eaaa8021d497e88c609031af135a3e7bf478e3', 'bridge-starter.png': 'c786d9bd564518f4344fc1fbc2b3d6ae2c975da9e3b38d8090b8277c97565d44', 'lighthouse-starter.png': 'd2405d6370c60f53d087df7b3bb146adcf423f9bc8f532946f7f5d8c979c3bd0', 'bridge.png': '6ef809000aecdac0805a30c2564ca706a62ee5347db51d8728e99bad2f2bf390', 'lighthouse.png': '1e830cffeb4bcb8a12436631ff6a27d56fffb6eeaa87d9c9a2b2b48bf29cff93', 'museum-order.txt': 'eccb0a9c4bb1ef868fb04e162a2a75b12eff96cd096bc99c16ece482b85f7720', 'museum-guide.md': '3a6ff0278ad5bae3a6c2d5bf75e5276a952be0d1190f44a42aee1549bde30e6a', 'bridge-caption.txt': '6ba79aaf2a582301b6537b1ef949869c0e52c60a2c4045c3ae6b07d6002e1f97', 'lighthouse-caption.txt': 'cef9cda9c1b79eb1dccfc92b6f0eabb6f60b353deef527bbce3bc2c8cf1468ff'}, 'pc-05/24': {'archive-route-starter.txt': '7a856e55591ecc205fa32cae671667d0e76e3264e1f670e1662ef69ea234b41d', 'archive-grid.svg': 'c77f101585c385696e2f77ee979e725a50b684d06772b8dbc8a5ab3104271b41', 'archive-route-example.txt': '128edb530ea829031e7470dedd58530fbe46f21043a3cffa7d93f5dcd016c206', 'archive-route-guide.md': 'dff491706ab9cd6f32b3d91d5e70bb8872743de79fe28ba1d721e84aeff4cf3d', 'archive-run.html': '0eb9e851d0f7ed1edddd42c0e81bc0edccd46212b2fed4777c202a485701c171'}, 'pc-06/26': {'handoff-plan-starter.txt': '25269f5ed3909d2136f333188f702d9faaef5d99c6e53a3cb229e698b1cfac91', 'handoff-example.txt': 'ba081476a2f297aa0e46b8361cc1f96a3c11e606e622c2b28102a6e0cbc9266a', 'handoff-guide.md': '2a2cec52604d604bc4b46c0a995e5827c437c595567ae5135779fa43ee48ea4e', 'handoff-run.html': 'e54ee38bd4539048e792f90b6d189b96d87bf66abbea87360cd646cb121ab94e'}}
LEGACY={'pc-03/15': '0124d4b782cf735ca5a633aad0056579c515ac1370f2007534db838f606abfd6', 'pc-04/16': 'f5dca1c0d3054fc8481f8c68dbc81dc14a9815efdc8d31d44d787c21eb812c5f', 'pc-05/24': '6f4a8212c96147676ac132313bb2edd3b064ba86112ede5f5e1b34809b5be5bd', 'pc-06/26': 'fd5a2a63d7955eba5f2f8a13c85874b69d649cd0affbbe5397a7fdad8055da19'}
FINALS={'bridge.png','lighthouse.png','bridge-caption.txt','lighthouse-caption.txt','museum-order.txt'}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def validate_asset(folder,name,data,check_text):
    assert 20<len(data)<50000 and sha(data)==ASSETS[folder][name]
    if name.endswith('.png'):
        assert data[:8]==b'\x89PNG\r\n\x1a\n'
        assert struct.unpack_from('>II',data,16)==(8,8) and data[24:26]==b'\x08\x06'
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
        assert e.tag=='{http://www.w3.org/2000/svg}svg' and e.get('viewBox')=='0 0 570 404'
        for n in e.iter():
            assert n.tag.split('}')[-1] in {'svg','title','rect','text'}
            assert not any(key.startswith('on') or 'href' in key or key in {'style','src'} for key in n.attrib)
            assert not any(re.search(r'url\s*\(',v,re.I) for v in n.attrib.values())
    elif name.endswith('.html'):
        assert b"default-src 'none'" in data and b"connect-src 'none'" in data
        assert data.count(b'<script>')==data.count(b'</script>')==1
        assert not re.search(br'<script\s+|<iframe|<form|<link|https?:|\bfetch\(',data,re.I)
    else:
        assert name.endswith(('.md','.txt'))

def validate_archive(folder,z,check_text):
    expected=ASSETS[folder]
    def path(name):
        return 'solution/'+('ready/' if folder=='pc-04/16' and name in FINALS else '')+name
    assert set(z.namelist())=={'README.md',*(path(k) for k in expected)}
    assert sha(z.read('README.md'))==LEGACY[folder]
    check_text('README.md',z.read('README.md'))
    assert z.testzip() is None
    for name in expected:
        p=path(name)
        assert z.getinfo(p).file_size<50000
        validate_asset(folder,name,z.read(p),check_text)
