"""Validate offline layout assets bound to Design lessons 29–31."""
import hashlib
import re
import xml.etree.ElementTree as ET
from web_later import ExampleHtml

ASSETS = {'radio-starter.svg': '75456b83bd21d9276d305762fb592b0847ae28d6faa2f7e1c5cd12ebe77ef3f1', 'radio-example.svg': '9ccd2cb715bfa2f2f42f192952791fc7fd3b2fd2524aac729c1081a060bb7144', 'radio-preview.html': 'b5c8b8057a04e42a57038aec2ea00e17d9eea5917950254fcd8ef74f39bfe0a4', 'quiet-map-grid.svg': 'de010efd5e7ce2a84cab778de9ceef26ac4542b2cc05341c642c0bfd627aec12', 'quiet-map.svg': '29817cab30a9109211ef65c6519f74775269f4c272a844188e3c399a6aa9cde4', 'quiet-960-starter.svg': '77fa023ba8e9a86527c16b4ce468a2c06f31353e6e48f60a44b9545c10d7e7d3', 'quiet-360-starter.svg': '8d682c15bb6a5a51d93fbaabb21cbde2dee49dc80525f57afaa8560abd6a28c1', 'quiet-960-example.svg': '7b7d906bb6d1ab5a5c5dcb77f9817bffb873092088957a9c73b5a8b5f4f48027', 'quiet-360-example.svg': '4d6d179aada65c25d4cfc04da7b0de045d447a28a373061bffd7f1329cfebad6', 'quiet-preview.html': 'db9980065525c1c444b0e3442600ce2c1a5375d36d661102df131ac31f4c4e98'}
PACKS = {'design-06/28': ['radio-starter.svg', 'radio-example.svg', 'radio-preview.html'], 'design-06/29': ['quiet-map-grid.svg', 'quiet-map.svg'], 'design-06/30': ['quiet-960-starter.svg', 'quiet-360-starter.svg', 'quiet-960-example.svg', 'quiet-360-example.svg', 'quiet-preview.html']}

def validate_asset(name,data,check_text):
    check_text(name,data)
    if name=='guide.md':
        assert len(data)<5000
        return
    assert 180<len(data)<10000 and hashlib.sha256(data).hexdigest()==ASSETS[name]
    if name.endswith('.svg'):
        root=ET.fromstring(data)
        assert root.tag=='{http://www.w3.org/2000/svg}svg'
        for node in root.iter():
            assert node.tag.split('}')[-1] in {'svg','rect','text','path','circle','g'}
            assert not any(key.startswith('on') or any(s in key for s in ('href','src','style')) for key in node.attrib)
    else:
        assert name.endswith('.html')
        assert not re.search(br'<(?:script|iframe|object|embed|link|base|form)\b|\son[a-z]+\s*=|src\s*=|http-equiv|url\s*\(',data,re.I)
        parser=ExampleHtml()
        parser.feed(data.decode('utf8'))
        parser.close()
        assert len(parser.refs)==1 and all(ref.startswith('#') and ref[1:] in parser.ids for ref in parser.refs)

def validate_archive(folder,z,check_text):
    names=PACKS[folder]+['guide.md']
    assert set(z.namelist())=={'README.md',*('solution/'+n for n in names)}
    check_text('README.md',z.read('README.md'))
    for name in names:
        key='solution/'+name
        assert z.getinfo(key).file_size<10000
        validate_asset(name,z.read(key),check_text)
