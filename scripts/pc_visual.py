"""Validate only the course-owned, editor-tested Photoshop/GIMP project files."""
from hashlib import sha256
from struct import unpack_from

approved={'paper-bird-starter.psd': '5a808f3fed325ee686e12d0a82f89b03720d748ac0af18afc20b6729d2447a2d', 'paper-bird-starter.xcf': '87c3f329efb3c4a64b8f55a21dcb1401394a38c4f506aaa6f4c49374091524eb', 'paper-bird-example.xcf': '35b221a7bc99975b3ed9317d9e199d29a7be7e3a9ab95441fd542918a00c8380', 'paper-bird-1430.png': '995dcdb0ded146bffd3c1c02c54bbc834064936e5fa9a8c30d477c7770dc79ba', 'paper-bird-1500.png': '1f174fbb0e8d257787fbee9ef4fe1e6bc96f73ff6dde7c4471a8045ee1771dd7'}

def validate_layered_file(name,data):
    assert name in approved and sha256(data).hexdigest()==approved[name]
    if name.endswith('.png'):
        assert data[:16]==bytes.fromhex("89504e470d0a1a0a0000000d49484452")
        assert unpack_from(">IIBB",data,16)==(400,300,8,6)
    elif name.endswith('.xcf'):
        assert data[:14] in (b'gimp xcf v011\0',b'gimp xcf v019\0')
        assert unpack_from('>III',data,14)==(400,300,0)
    else:
        assert name.endswith('.psd') and data[:12]==b'8BPS\x00\x01'+bytes(6)
        assert unpack_from('>HIIHH',data,12)==(3,300,400,8,3)
