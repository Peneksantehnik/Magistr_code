"""Exact validated editable Excel and Minecraft paper-project members."""
import hashlib, io, re, zipfile
from xml.etree import ElementTree as ET
META={'pc-06/29': {'storage-plan-starter.svg': '4149c6499224732329ad2461f207afbfe730d75fbce7b2f6e55a4a8a42b2c781', 'storage-plan-example.svg': '8d98c32b2935cf3fc6702a06fbde5e48b22c3330bb311b81e75621e1fcd2d7ce', 'storage-checklist-starter.txt': '9674ed9ecc553fd75b1d75923a4f8679ff5058b4e39c1de66e67049ee62167ee', 'storage-checklist-example.txt': '36d29d3997c16e3df70e95d72c3aa24a133fc737324f0259f1e3ea8623982275', 'storage-guide.md': '66d9567a647c89643a0c55b488c215d90676741923de8bd06d1695509af9ce2a'}, 'pc-06/30': {'park-plan-starter.svg': '62e45a0e401ac2c5cd3e15c470d298cb737b98dc7af873ddb126a0e561aef2d5', 'park-plan-example.svg': '7a3ba2876a7905c5ae405f16c333e3bd313f58df6953ce3369c9fd3845b66c45', 'park-budget-starter.txt': '7180bbca1f24646c16fb69c34b3f11f8cb5859e33b0ac62e77dfbaaed40b609a', 'park-budget-example.txt': 'e95d3dec245d51ddb2a3a610c5b9589eca86a247d607f38cb8ac0d08e734dc8d', 'park-guide.md': '6e161570dba300d708d00aa21c1bf12e9135df36f242a23e0ba2f5a7e5be5085'}, 'pc-11/55': {'catalog-starter.xlsx': '666b6a21b7f106f2843bc705354e1e24cd7a9364e170ae1803f15995e6562221', 'catalog-example.xlsx': '611b20e8cd4972658389c46d53f3194a57e7170a0bfac9f234c8cd4806b32ad9', 'catalog-guide.md': 'ea8af8c4417164e45dbf5e72fba287acbccb86c2d5ae999b27454e1739c3077e'}}
LEGACY={'pc-06/29': 'd469eee12c7a848963c5fc73ae2e63e6873b27a19aa637c662d35de568b5aef3', 'pc-06/30': 'a835f07c7f19d0d7fd02bcc81b461467268410d1f10430399dbf91d7ff741dee', 'pc-11/55': 'e6f9e3e1d78847c0c99ecc14326e098c5d230bc427b40fb25a863c33736906de'}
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
        assert name.endswith('.xlsx')
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            names=set(z.namelist())
            assert z.testzip() is None and not any('vbaproject' in x.lower() for x in names)
            assert '[Content_Types].xml' in names
            for key in names:
                if key.endswith('.rels'):
                    assert all(r.attrib.get('TargetMode')!='External' for r in ET.fromstring(z.read(key)))
            assert {'xl/workbook.xml','xl/worksheets/sheet1.xml','xl/styles.xml'} <= names
            sheet=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
            assert len([n for n in sheet.iter() if n.tag.endswith('}f')])==4
def validate_archive(folder,z,check_text):
    expected={'README.md'}|{'solution/'+n for n in META[folder]}
    assert set(z.namelist())==expected and len(z.namelist())==len(expected)
    assert sha(z.read('README.md'))==LEGACY[folder]
    for name in META[folder]:
        validate_asset(folder,name,z.read('solution/'+name),check_text)
