"""Validate only the pinned native PPTX projects for design lessons 11–14."""
import hashlib
from io import BytesIO
from pathlib import PurePosixPath
import posixpath
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from pc_presentation import A, P, R, ns

ASSETS={'paper-navigator-starter.pptx': ('d608328e4aa870518555fb554d60f808624d53cad3470d9f6af74cf3a2243a9f', 11),
 'paper-navigator-example.pptx': ('f0560b1cbb8265ce317d3a979a5ea09368c0c4e73f57dd8de1eb8ef709144b6a', 11),
 'sort-animation-starter.pptx': ('14fd1c2c2f92ea466615453cb2ca8ccc845aab2fa596c7de542210277f2639bd', 12),
 'sort-animation-example.pptx': ('a061a68cebd0ea2495dd43520ce507d6c7951d826d797735d3b6acda85b585ef', 12),
 'exhibit-report-starter.pptx': ('4e12a31aa73c0b9b71750adb83dc6b3e36d8ccb1c8a9ed41c4610a04de2d80bf', 13),
 'exhibit-report-example.pptx': ('fccba1ef644707c1a5b9b6c091551af03453e8aa595f9d657464870feecbbe5e', 13)}

PACKS={'design-03/11': {'README.md': '9dde772b5ee7b6bf6a4eec78caab41e234b227506366617f54e6f92cd5431144',
                  'solution/paper-navigator-example.pptx': 'f0560b1cbb8265ce317d3a979a5ea09368c0c4e73f57dd8de1eb8ef709144b6a',
                  'solution/paper-navigator-guide.md': 'e0c7ae82b50600584242b65fe59785f216face5917a68587236735555f093dfc',
                  'solution/paper-navigator-starter.pptx': 'd608328e4aa870518555fb554d60f808624d53cad3470d9f6af74cf3a2243a9f'},
 'design-03/12': {'README.md': '6ad1ea74849c45f9945b60039bbe24a23ea0f76318fb8a9767e09176ec7be246',
                  'solution/sort-animation-example.pptx': 'a061a68cebd0ea2495dd43520ce507d6c7951d826d797735d3b6acda85b585ef',
                  'solution/sort-animation-guide.md': 'a3370c662791c2c325b7fb13e21fc4eb9281e2f650ddc13fa9881293fdcffadf',
                  'solution/sort-animation-starter.pptx': '14fd1c2c2f92ea466615453cb2ca8ccc845aab2fa596c7de542210277f2639bd'},
 'design-03/13': {'README.md': 'ae87bd38928bbcf3c70849516accfc07099443c8117149eab1261c50032c9872',
                  'solution/exhibit-report-example.pptx': 'fccba1ef644707c1a5b9b6c091551af03453e8aa595f9d657464870feecbbe5e',
                  'solution/exhibit-report-guide.md': '7c9afc675492767b4a7d37b8729843d43812a70ac9b2258745075e6e6242f74c',
                  'solution/exhibit-report-starter.pptx': '4e12a31aa73c0b9b71750adb83dc6b3e36d8ccb1c8a9ed41c4610a04de2d80bf'}}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def validate_asset(name,data,check_text):
    expected,lesson=ASSETS[name]
    assert 18000<len(data)<40000 and sha(data)==expected
    total=1 if lesson==12 else 4
    with ZipFile(BytesIO(data)) as z:
        names=z.namelist()
        assert len(names)==len(set(names))<=45 and z.testzip() is None
        assert sum(info.file_size for info in z.infolist())<230000
        assert {'[Content_Types].xml','_rels/.rels','ppt/presentation.xml','ppt/_rels/presentation.xml.rels'}<=set(names)
        for info in z.infolist():
            member=info.filename
            assert not PurePosixPath(member).is_absolute() and '..' not in PurePosixPath(member).parts
            assert chr(92) not in member and member.endswith(('.xml','.rels')) and info.file_size<50000
            assert not re.search(r'vba|externalLink|embeddings|ActiveX|connections',member,re.I)
            xml=z.read(info)
            assert b'<!DOCTYPE' not in xml.upper() and b'<!ENTITY' not in xml.upper()
            check_text(member,xml)
            root=ET.fromstring(xml)
            if member.endswith('.rels'):
                base=member.split('_rels/',1)[0]
                for rel in root:
                    assert rel.get('TargetMode','').lower()!='external'
                    target=rel.get('Target','')
                    assert target and ':' not in target and chr(92) not in target
                    resolved=posixpath.normpath(target[1:] if target.startswith('/') else base+target)
                    assert resolved in names,(member,target,resolved)
            if member=='[Content_Types].xml':
                assert not any('macroenabled' in node.get('ContentType','').lower() for node in root)
        main=ET.fromstring(z.read('ppt/presentation.xml'))
        assert len(main.findall('./p:sldIdLst/p:sldId',ns))==total
        assert sorted(x for x in names if re.fullmatch(r'ppt/slides/slide[0-9]+\.xml',x))==[f'ppt/slides/slide{k}.xml' for k in range(1,total+1)]
        for k in range(1,total+1):
            s=ET.fromstring(z.read(f'ppt/slides/slide{k}.xml'))
            assert s.find('.//p:pic',ns) is None and len(s.findall('.//p:sp',ns))>=3
            rel=ET.fromstring(z.read(f'ppt/slides/_rels/slide{k}.xml.rels'))
            to={e.get('Id'):e.get('Target') for e in rel if e.get('Type')==R+'/slide'}
            jumps=s.findall('.//a:hlinkClick',ns)
            expected=([2,2],[3,3,1,1],[4,4,2,2],[1,1])[k-1] if lesson==11 else []
            assert [to[v.get(f'{{{R}}}id')] for v in jumps]==[f'slide{i}.xml' for i in expected]
            assert len(to)*2==len(jumps) and all(j.get('action')=='ppaction://hlinksldjump' for j in jumps)
            timing=s.find('p:timing',ns)
            animated=lesson==12 and name.endswith('-example.pptx')
            assert (timing is not None)==animated
            if animated:
                ids={e.get('name'):e.get('id') for e in s.findall('.//p:cNvPr',ns)}
                motion=timing.findall('.//p:animMotion',ns); assert len(motion)==1
                assert motion[0].get('path')=='M 0 0 L 0.5390625 0 E'
                assert motion[0].find('p:cBhvr/p:cTn',ns).get('dur')=='1000'
                assert motion[0].find('p:cBhvr/p:tgtEl/p:spTgt',ns).get('spid')==ids['Token A7']
                set_nodes=timing.findall('.//p:set',ns);assert len(set_nodes)==2
                assert all(n.find('p:cBhvr/p:tgtEl/p:spTgt',ns).get('spid')==ids['Notice A7'] for n in set_nodes)
                assert [n.find('p:to/p:strVal',ns).get('val') for n in set_nodes]==['visible','hidden']
                assert [n.get('delay') for n in timing.findall('.//p:cond',ns)].count('1300')==1
                assert sum(n.get('nodeType')=='clickEffect' for n in timing.iter())==2
            if lesson==11 and k==3:
                assert len([g for g in s.findall('.//p:grpSp',ns) if len(g.findall('p:sp',ns))>=3])==2

def validate_archive(folder,z,check_text):
    pack=PACKS[folder]
    assert set(z.namelist())==set(pack) and len(z.infolist())==len(pack)
    for member,digest in pack.items():
        info=z.getinfo(member)
        assert info.flag_bits&1==0 and 0<info.file_size<40000
        data=z.read(info)
        assert sha(data)==digest
        name=member.split('/')[-1]
        if name.endswith('.pptx'):
            validate_asset(name,data,check_text)
        else:
            assert name.endswith('.md') and len(data)<2500
            check_text(name,data)
