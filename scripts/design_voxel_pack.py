"""Pin reviewed lesson voxel and print assets to their exact bytes."""
import hashlib
import struct

ASSETS = {'signal-base.vox': 'db53ce3de2b4468a1cc2f22ed05bedcf1b28eafd137754e6899cb435f15d15a0', 'signal-stop.vox': 'b6dcba3e80736b6a61cd38ce3c8f7065cb39d0ecea0bf9bb2977197f11d40468', 'signal-go.vox': '5e1a18c9c50a3f69e2c68e8d8557500c24aa33e1d1c3148c18ce1583d863aa59', 'signal-stop.png': 'cc6f222261fdf6f02db2e284061064fbdc9e5e4990d6537b0a5422b34dac1bb8', 'signal-go.png': 'fd2696c4ac6c8e63df142e5494fecf893e2e87fbad88efe793009c2aa8afe147', 'label-base.vox': '135922835d91e1efe95cc190f7e49483649cee108d822a74ab19fdff596ef027', 'label-relief.vox': 'e23dbf76c0e02c9044236bbf02eff73b8bc88aa8f71537d7a4f74482f34eb6d1', 'label-relief.stl': '90c595498f00e93fc30feab4b018cd1a7c045336838e2f7adf50a267ad665b20', 'label-sections.png': '87890a0f67d88e90b2b7939f0d2a16382e08efc57c244ffdcfc1707b6c9e6bac', 'label-relief.png': '139c59e88d2596bedb6c32ca3ab17c219f70e9735f80e413e895de73dd1194c3'}
PACKS = {'design-05/22': ['signal-base.vox', 'signal-stop.vox', 'signal-go.vox', 'signal-stop.png', 'signal-go.png'], 'design-05/23': ['label-base.vox', 'label-relief.vox', 'label-relief.stl', 'label-sections.png', 'label-relief.png']}

def validate_asset(name,data,check_text):
    if name=='guide.md':
        assert len(data)<5000
        check_text(name,data)
        return
    assert 20<len(data)<100000 and hashlib.sha256(data).hexdigest()==ASSETS[name]
    if name.endswith('.vox'):
        assert data[:12]==b'VOX \x96\x00\x00\x00MAIN'
        if name in ('signal-stop.vox','signal-go.vox'):
            # Exact native MATL extension: only the designated colour emits.
            palette=4 if name=='signal-stop.vox' else 5
            offset=data.index(b'MATL')
            size,children,material,total=struct.unpack_from('<IIII',data,offset+4)
            assert offset+12+size==len(data) and children==0 and material==palette and total==4
            assert b'_type' in data[offset:] and b'_emit' in data[offset:] and b'_flux' in data[offset:]
    elif name.endswith('.stl'):
        assert len(data)==84+50*struct.unpack_from('<I',data,80)[0]
    else:
        assert data[:8]==b'\x89PNG\r\n\x1a\n'

def validate_archive(folder,z,check_text):
    names=PACKS[folder]+['guide.md']
    assert set(z.namelist())=={'README.md',*('solution/'+n for n in names)}
    check_text('README.md',z.read('README.md'))
    for name in names:
        key='solution/'+name
        assert z.getinfo(key).file_size<100000
        validate_asset(name,z.read(key),check_text)
