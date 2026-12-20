"""Validate only the course-owned, editor-tested Photoshop/GIMP project files."""
from hashlib import sha256
from struct import unpack_from

approved={'paper-bird-starter.psd': '5a808f3fed325ee686e12d0a82f89b03720d748ac0af18afc20b6729d2447a2d', 'paper-bird-starter.xcf': '87c3f329efb3c4a64b8f55a21dcb1401394a38c4f506aaa6f4c49374091524eb', 'paper-bird-example.xcf': '35b221a7bc99975b3ed9317d9e199d29a7be7e3a9ab95441fd542918a00c8380', 'paper-bird-1430.png': '995dcdb0ded146bffd3c1c02c54bbc834064936e5fa9a8c30d477c7770dc79ba', 'paper-bird-1500.png': '1f174fbb0e8d257787fbee9ef4fe1e6bc96f73ff6dde7c4471a8045ee1771dd7'}

approved.update({'window-starter.psd': 'feb2adc719ef993e42f61b05498954b8ebe6e762b9ce7618a47f90513564d1ca', 'window-starter.xcf': '426c866e6707a855812052dafddde1c6438c6e9f9a39b4a5db507a3c53efb78b', 'window-example.xcf': 'f52e5946db8942a32a08ee1bc12891d875f23cc38d5aed682a3515cd9c3bd602', 'window-open.png': '3933dddcd901352343ebe0de5b38ad64829b50c872a14d8fd90237477bc51c57', 'window-closed.png': '33defb2ca2404db8d637e169cef0bce75972c9e4f81444fa5b794a2e2a3db51f', 'window-object.png': 'ee0ae3c039cd859790288fe3a4c2bd23faebd7c7aca951a9924b5f0cda919a1f', 'lighthouse-frames.psd': 'dc6d95c44b24f0701ffb0e3a0931b4086d3663c24136f7abb58667a2008445fb', 'lighthouse.xcf': 'bce739213f897cf8212af7f89c59103969a775a58de94a8758dae679002952fa', 'lighthouse.gif': '4d3a7f6519fdff498272ddb03a74fe0f2aefecc40f71ea411628249d14fc989a', 'lighthouse-timing.csv': '2ac328ee84df358defceb4f57f476d4b990e3be213d5f607f1c5fedde98077ed'})

def validate_layered_file(name,data):
    assert name in approved and sha256(data).hexdigest()==approved[name]
    w,h=(480,320) if name.startswith('window-') else (180,100) if name.startswith('lighthouse') else (400,300)
    if name.endswith('.png'):
        assert data[:16]==bytes.fromhex("89504e470d0a1a0a0000000d49484452")
        assert unpack_from(">IIBB",data,16)==(w,h,8,6)
    elif name.endswith('.xcf'):
        assert data[:14] in (b'gimp xcf v011\0',b'gimp xcf v019\0')
        assert unpack_from('>III',data,14)==(w,h,0)
    elif name.endswith('.gif'):
        assert data[:6]==b'GIF89a' and unpack_from('<HH',data,6)==(w,h)
    elif name.endswith('.csv'):
        rows=data.decode('utf-8-sig').splitlines()
        assert [row.split(';')[-1] for row in rows[1:]]==['120']*5+['500']
    else:
        assert name.endswith('.psd') and data[:12]==b'8BPS\x00\x01'+bytes(6)
        assert unpack_from('>HIIHH',data,12)==(3,h,w,8,3)
