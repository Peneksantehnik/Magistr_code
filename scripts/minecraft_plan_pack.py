"""Validate offline SVG and browser navigation training for lessons 23–24."""
import hashlib
from xml.etree import ElementTree as ET

ASSETS={'lesson-23-starter.svg': '49d03fc8e26d3e01de7168fc35814efe65ed6f4ffc2d6377415e019450359e59', 'lesson-23-map.svg': 'd375ba2a18e15d7d283d8613edcd65454823e9df6c3079caf07f148b0ddb79b1', 'lesson-23-views.svg': 'ce2d5040a6251033ee1c69a06c509dac29722f9167d2d2de893997de16114e5b', 'lesson-23-walk.html': '65c845c12d7c551918bb98246a1693dc31c6fd5398fe488f1fee8386e9b9ec0a', 'guide-23.md': '51a08712008a0cc211c3bbe04a2db569fba2ea83eddb14ea3fba3bc3dc901c17', 'lesson-24-starter.svg': 'aee79472995db8192ccd978979db31edd785406e9a2ecf3e17ff4cf3220b562f', 'lesson-24-map.svg': 'c3eb466a158f864fa3b10bc08f64b288c140f3fd39046b932530bd6e175cf006', 'lesson-24-walk.html': 'bca5b67df265463504c828117bee138c4699a0aaecf9aea9b42eeb09752ad322', 'guide-24.md': '208ac5c8b7cee7028a2bb8a1e8fe3d73fcf6ae693b30c024d3c89b6cf9524b6b'}
PACKS={23: ['lesson-23-starter.svg', 'lesson-23-map.svg', 'lesson-23-views.svg', 'lesson-23-walk.html', 'guide-23.md'], 24: ['lesson-24-starter.svg', 'lesson-24-map.svg', 'lesson-24-walk.html', 'guide-24.md']}

def validate_asset(name,data,check_text):
    check_text(name,data)
    assert len(data)<40000 and hashlib.sha256(data).hexdigest()==ASSETS[name]
    if name.endswith('.svg'):
        svg=ET.fromstring(data)
        assert svg.tag=='{http://www.w3.org/2000/svg}svg' and svg.get('viewBox')=='0 0 760 530'
        assert all(e.tag.rsplit('}',1)[-1] in {'svg','title','rect','text','line','polyline'} and not any(k.startswith('on') or 'href' in k for k in e.attrib) for e in svg.iter())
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
