"""Exact validated editable Office and paper-project members."""
import hashlib, io, re, zipfile
from xml.etree import ElementTree as ET
META={'pc-04/20': {'exhibit-starter.pptx': '28a8f502acd101db9943d5ed9edb3008a32d2c686ddb467de7992bfbf7773342', 'exhibit-example.pptx': '44f5135096e2c8b94bbfe45770e5cf433bd7933aa5aceca72e5d205170f1d9d9', 'exhibit-rubric-starter.docx': '5cd94589e7d9e334ecd9a834829c795b3589dc1ee03fe4f1ef1a0db88d492688', 'exhibit-rubric-example.docx': 'f32b680849385bfea632157b2e3bf0887a57510b098b8b2156dab8bfabfd20b3', 'exhibit-guide.md': '8edeaf899189ff45b27bde0f62509a64d742da9780ff291009d2eebfbe72fb81'}, 'pc-05/23': {'courier-board-starter.svg': '39ce52f8e38934383b1d4958d75fe387be541154ab1e24c222dc78a27ca3ad03', 'courier-board-example.svg': '160efa8965ac752999133f323ae3eae9477547d744f53f4e784dc5e3b20b8c64', 'courier-trace-starter.txt': '40d2b8c894dd0dc2fb5762f79afa5134399b305ff93f1df4181ab71dae57dfef', 'courier-trace-example.txt': '002c270a4c187b4206acdefbb354e4a9eee578de605674f1146f479e3b6490f7', 'courier-guide.md': 'c1e1623e5f43c697a8ba49b5dfd2c2f9682833a2c9caabebe297663b2c4c1929'}}
LEGACY={'pc-04/20': '0e1b3ddeca4f16e38d9ac3ac2cac5eacf2a35ca09f9a2d2eb928cffe2f690fb5', 'pc-05/23': '68dcb5e61e8b3067908e6f452587beaffd675bc3ee481376c8b2dd7ec15f4ac5'}
def sha(data):
    return hashlib.sha256(data).hexdigest()
def validate_asset(folder,name,data,check_text):
    assert isinstance(data,bytes) and 0 < len(data) <= 40000
    assert sha(data)==META[folder][name],name
    if name.endswith(('.md','.txt')):
        check_text(name,data)
    elif name.endswith('.svg'):
        root=ET.fromstring(data)
        assert root.tag=='{http://www.w3.org/2000/svg}svg' and 'viewBox' in root.attrib
        assert not any(n.tag.rsplit('}',1)[-1] in ('script','foreignObject','image') for n in root.iter())
        assert not re.search(rb'(?:\b(?:xlink:)?href=|\bon[a-z]+=|<!DOCTYPE)',data)
    else:
        assert name.endswith(('.docx','.pptx'))
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            names=set(z.namelist())
            assert z.testzip() is None and not any('vbaproject' in x.lower() for x in names)
            assert '[Content_Types].xml' in names
            for key in names:
                if key.endswith('.rels'):
                    assert all(r.attrib.get('TargetMode')!='External' for r in ET.fromstring(z.read(key)))
            if name.endswith('.docx'):
                assert {'word/document.xml','word/styles.xml','word/numbering.xml'} <= names
                elem=ET.fromstring(z.read('word/document.xml'))
                assert sum(n.tag.endswith('}tbl') for n in elem.iter())==1
            else:
                assert 'ppt/presentation.xml' in names
                assert len([n for n in names if re.fullmatch(r'ppt/slides/slide[0-9]+\.xml',n)])==4
def validate_archive(folder,z,check_text):
    expected={'README.md'}|{'solution/'+n for n in META[folder]}
    assert set(z.namelist())==expected and len(z.namelist())==len(expected)
    assert sha(z.read('README.md'))==LEGACY[folder]
    for name in META[folder]:
        validate_asset(folder,name,z.read('solution/'+name),check_text)
