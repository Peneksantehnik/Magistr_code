"""Check the exact native lesson decks, links and click-to-reveal shapes."""
from pathlib import PurePosixPath
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import re

P='http://schemas.openxmlformats.org/presentationml/2006/main'
A='http://schemas.openxmlformats.org/drawingml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
ns={'p':P,'a':A,'r':R}
qa={1:[2],2:[3,4,5,8],3:[2,4],4:[2,5],5:[6,3],6:[7,4,5],7:[8,6],8:[2]}

def validate_presentation(path, lesson, example, check_text):
    assert path.stat().st_size<65000
    total=4 if lesson==19 else 8
    with ZipFile(path) as z:
        names=z.namelist()
        assert z.testzip() is None and len(names)==len(set(names))
        assert {'[Content_Types].xml','ppt/presentation.xml','ppt/_rels/presentation.xml.rels'}<=set(names)
        for name in names:
            piece=PurePosixPath(name)
            assert not piece.is_absolute() and '..' not in piece.parts and chr(92) not in name
            assert not re.search(r'vba|externalLink|embeddings|ActiveX|connections',name,re.I)
            data=z.read(name)
            if name=='docProps/thumbnail.jpeg':
                assert data[:2]==bytes.fromhex('ffd8')
                continue
            assert name.endswith(('.xml','.rels')),name
            check_text(name,data)
            node=ET.fromstring(data)
            assert not any(e.get('TargetMode','').lower()=='external' for e in node.iter()),name
        main=ET.fromstring(z.read('ppt/presentation.xml'))
        assert len(main.findall('./p:sldIdLst/p:sldId',ns))==total
        for num in range(1,total+1):
            s=ET.fromstring(z.read(f'ppt/slides/slide{num}.xml'))
            rel=ET.fromstring(z.read(f'ppt/slides/_rels/slide{num}.xml.rels'))
            dest={e.attrib['Id']:e.attrib['Target'] for e in rel if e.attrib['Type']==R+'/slide'}
            jumps=s.findall('.//a:hlinkClick',ns)
            assert [dest[e.get(f'{{{R}}}id')] for e in jumps]==[f'slide{i}.xml' for i in (qa[num] if lesson==22 else [])]
            assert all(e.get('action')=='ppaction://hlinksldjump' for e in jumps)
            assert len(dest)==len(jumps)
            t=s.find('p:timing',ns)
            animated=example and num==(4 if lesson==19 else 7)
            assert (t is not None)==animated
            if animated:
                target=t.find('.//p:spTgt',ns)
                assert target is not None
                assert len([e for e in s.findall('.//p:cNvPr',ns) if e.get('id')==target.get('spid') and e.get('name')=='Reveal answer'])==1
                assert any(e.get('nodeType')=='clickEffect' for e in t.iter())
        assert len([name for name in names if re.fullmatch(r'ppt/slides/slide\d+\.xml',name)])==total

def validate_presentation_practice(path, kind, check_text):
    expected=6 if kind=='practice' else 4
    assert path.stat().st_size<65000
    with ZipFile(path) as z:
        names=z.namelist()
        assert z.testzip() is None and len(names)==len(set(names))
        assert {'[Content_Types].xml','ppt/presentation.xml','ppt/_rels/presentation.xml.rels'}<=set(names)
        for name in names:
            member=PurePosixPath(name)
            assert not member.is_absolute() and '..' not in member.parts and chr(92) not in name
            assert not re.search(r'vba|externalLink|embeddings|ActiveX|connections',name,re.I)
            data=z.read(name)
            if name=='docProps/thumbnail.jpeg':
                assert data[:2]==bytes.fromhex('ffd8')
                continue
            assert name.endswith(('.xml','.rels')),name
            check_text(name,data)
            assert not any(n.get('TargetMode','').lower()=='external' for n in ET.fromstring(data).iter())
        main=ET.fromstring(z.read('ppt/presentation.xml'))
        assert len(main.findall('./p:sldIdLst/p:sldId',ns))==expected
        for num in range(1,expected+1):
            s=ET.fromstring(z.read(f'ppt/slides/slide{num}.xml'))
            assert s.find('./p:timing',ns) is None and not s.findall('.//p:pic',ns)
            assert len(s.findall('.//p:sp',ns))>=6
            assert all(t.text for t in s.findall('.//a:t',ns))
        n=3
        s=ET.fromstring(z.read(f'ppt/slides/slide{n}.xml'))
        shapes={e.get('name') for e in s.findall('.//p:cNvPr',ns)}
        required={'Model card A','Model card B','Model card C'} if kind=='practice' else {'Editable object 1','Editable object 2','Editable object 3'}
        assert required<=shapes
