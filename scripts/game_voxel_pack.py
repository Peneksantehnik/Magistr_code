"""Constrain the two native VOX packs and their rendered PNG reference views."""
import hashlib
import struct

ASSETS={'token-starter.vox': '6ee2112119c64bdc0e688670d4e4049544b922778d427057a0ec0d7805597ed0', 'token-notch.vox': '9573556a61de9248dfd0163e8cd366888eafeec2eb218d0a3b413a807796b57f', 'token-tab.vox': '6f331004d771d034ce42db7f77ecc59bfa821bb99ce5f8c5a0b2dea23c2e1566', 'token-relief.vox': 'ab9b07028a54afc04d57bcf060d047a6a48458e374f58e8487aa2a704b54bc13', 'tokens-views.png': '0dbf58f82e904871e2b803bbeb6cf04483b03a33f94da837ab23efe9a4d1e2c2', 'pavilion-starter.vox': '5d5407c92110b87b00eb4b5a5aeec504d446f01e9bcccd35c393cde0609d21c4', 'lunar-pavilion.vox': '0790beda0653b0ee41f136e2beb153e397d695ed3dbdf3f0ee44df51c86f0ffe', 'pavilion-views.png': '50d1ba39fcf313ffa3a646be9df6bcdaae5c55d90ea75c8074bdb71f7ad416e3', 'pavilion-front.png': '233aaf78d7c3c2e5fa77ae9b2d42b3d3f78c9494df07b10414a4760bc209da98', 'pavilion-rear.png': '775dae2210d37ff9d59186790470ed8c1809bffd0afd8e3b8c3c0fdae0e90593'}
PACKS={16: ['token-starter.vox', 'token-notch.vox', 'token-tab.vox', 'token-relief.vox', 'tokens-views.png'], 17: ['pavilion-starter.vox', 'lunar-pavilion.vox', 'pavilion-views.png', 'pavilion-front.png', 'pavilion-rear.png']}

SIZES={'token-starter.vox':(8,8,1,64),'token-notch.vox':(8,8,2,116),'token-tab.vox':(10,7,2,116),
       'token-relief.vox':(8,8,3,100),'pavilion-starter.vox':(10,10,1,100),'lunar-pavilion.vox':(10,10,7,172)}

def validate_asset(name,data,check_text):
    if name=='guide.md':
        assert len(data)<5000
        check_text(name,data)
        return
    assert 180<len(data)<225000 and hashlib.sha256(data).hexdigest()==ASSETS[name]
    if name.endswith('.png'):
        assert data[:8]==b'\x89PNG\r\n\x1a\n'
        dims=struct.unpack_from('>II',data,16)
        assert dims=={'tokens-views.png':(640,753),'pavilion-views.png':(896,371),'pavilion-front.png':(448,336),'pavilion-rear.png':(448,336)}[name]
        return
    assert data[:12]==b'VOX \x96\x00\x00\x00MAIN' and data[20:24]==b'SIZE' and data[44:48]==b'XYZI'
    w,h,z,n=SIZES[name]
    assert struct.unpack_from('<III',data,32)==(w,h,z) and struct.unpack_from('<I',data,56)[0]==n
    records=[tuple(data[i:i+4]) for i in range(60,60+n*4,4)]
    assert len({(i,j,k) for i,j,k,c in records})==n
    assert all(0<=i<w and 0<=j<h and 0<=k<z and 1<=c<=6 for i,j,k,c in records)
    assert data[60+n*4:64+n*4]==b'RGBA'

def validate_archive(n,z,check_text):
    expected=PACKS[n]+['guide.md']
    assert set(z.namelist())=={'README.md',*('solution/'+k for k in expected)}
    check_text('README.md',z.read('README.md'))
    for k in expected:
        name='solution/'+k
        assert z.getinfo(name).file_size<225000
        validate_asset(k,z.read(name),check_text)
