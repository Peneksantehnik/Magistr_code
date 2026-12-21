"""Validate offline SVG and browser navigation training for lessons 21–24."""
import hashlib
from xml.etree import ElementTree as ET

ASSETS={'lesson-23-starter.svg': '49d03fc8e26d3e01de7168fc35814efe65ed6f4ffc2d6377415e019450359e59', 'lesson-23-map.svg': 'd375ba2a18e15d7d283d8613edcd65454823e9df6c3079caf07f148b0ddb79b1', 'lesson-23-views.svg': 'ce2d5040a6251033ee1c69a06c509dac29722f9167d2d2de893997de16114e5b', 'lesson-23-walk.html': '65c845c12d7c551918bb98246a1693dc31c6fd5398fe488f1fee8386e9b9ec0a', 'guide-23.md': '51a08712008a0cc211c3bbe04a2db569fba2ea83eddb14ea3fba3bc3dc901c17', 'lesson-24-starter.svg': 'aee79472995db8192ccd978979db31edd785406e9a2ecf3e17ff4cf3220b562f', 'lesson-24-map.svg': 'c3eb466a158f864fa3b10bc08f64b288c140f3fd39046b932530bd6e175cf006', 'lesson-24-walk.html': 'bca5b67df265463504c828117bee138c4699a0aaecf9aea9b42eeb09752ad322', 'guide-24.md': '208ac5c8b7cee7028a2bb8a1e8fe3d73fcf6ae693b30c024d3c89b6cf9524b6b'}
PACKS={23: ['lesson-23-starter.svg', 'lesson-23-map.svg', 'lesson-23-views.svg', 'lesson-23-walk.html', 'guide-23.md'], 24: ['lesson-24-starter.svg', 'lesson-24-map.svg', 'lesson-24-walk.html', 'guide-24.md']}

ASSETS.update({'agent-starter.svg': '6f2c392e9cb23c87129acc3708bbadd844b619ff4e6224a9b7b9e3b24943869d', 'agent-example.svg': 'f4c1e2912967c2661ae91d6fb4898eeb89b112e2e4318700377b3fd09a394427', 'agent-run.html': '8f8b9ea8c03d5a2891458344f9504fc5ef550df979b42c182ccc8e6fec31d77e', 'guide-21.md': 'f21cf7733f64d1a5f6608241bc2496b71fb4b237eca653e08d54b98db3a8330e', 'pavilion-starter.svg': 'bf27288fca6ef32dd7a73a5cb5a7af27979ecd8653e40d9da07c39dcbf509330', 'pavilion-example.svg': 'b634e78e06d7d45f632e355785efe6ee3b0995a62c2c5dcd7b926ff827d70dc6', 'pavilion-layers.html': '3841f89364f5c06261c8b9b7547d86f5cb3e79b8f41496f80e973245b52ee74b', 'guide-22.md': 'f9b8846a8cc47e635a8b86033c9a13ec08c570687beb7e4ad90802b9383b120e'})
PACKS.update({21: ['agent-starter.svg', 'agent-example.svg', 'agent-run.html', 'guide-21.md'], 22: ['pavilion-starter.svg', 'pavilion-example.svg', 'pavilion-layers.html', 'guide-22.md']})

def validate_asset(name,data,check_text):
    check_text(name,data)
    assert len(data)<40000 and hashlib.sha256(data).hexdigest()==ASSETS[name]
    if name.endswith('.svg'):
        svg=ET.fromstring(data)
        assert svg.tag=='{http://www.w3.org/2000/svg}svg' and svg.get('viewBox') in {'0 0 760 530','0 0 700 355','0 0 700 374'}
        assert all(e.tag.rsplit('}',1)[-1] in {'svg','title','rect','text','line','polyline','g','circle','path'} and not any(k.startswith('on') or 'href' in k for k in e.attrib) for e in svg.iter())
    if name.endswith('.html'):
        assert b"default-src 'none'" in data and b"connect-src 'none'" in data
        assert data.count(b'<script>')==data.count(b'</script>')==1
        assert b'<script src=' not in data and b'<iframe' not in data and b'<form' not in data

def validate_archive(n,z,check_text):
    expected=PACKS[n]
    assert set(z.namelist())=={'README.md',*('solution/'+k for k in expected)}
    check_text('README.md',z.read('README.md'))
    for k in expected:
        p='solution/'+k
        assert z.getinfo(p).file_size<40000
        validate_asset(k,z.read(p),check_text)
