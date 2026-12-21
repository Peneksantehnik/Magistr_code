"""Validate the two offline, extension-free Scratch routes."""
from hashlib import md5, sha256
from io import BytesIO
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import json,re,struct

ASSETS={'diver-archive-starter.sb3': 'a5769d9f7b4027cc68df8289a97d30c15eeb39a4113d4eacdb27ce0823a44c62', 'diver-archive.sb3': '4aa00a57dacd5f0091c9cb511abfce39e1ca16449262dd67efb6aae93a81fdfb', 'diver-archive-engine.png': '059371e10d60c9d9bf41b0e9df90b6b990fdbb0e5b4c638f23abe5e70b852384', 'weather-road-starter.sb3': 'd3872b13676c2a0a272a2dc0d688d22035b3338ca18c0724fa43213b7450ba3d', 'weather-road.sb3': 'a99fcdb19d6e9104a16923fa815740eff71619c8355a6ff03a7fa44321809345', 'weather-road-engine.png': '9a848914427f8073d972c9116200ff18b35668d7d38bed64122927897fba699f'}
PACKS={13: ['diver-archive-starter.sb3', 'diver-archive.sb3', 'diver-archive-engine.png'], 14: ['weather-road-starter.sb3', 'weather-road.sb3', 'weather-road-engine.png']}

def validate_asset(name,data,check_text):
    if name=='guide.md':
        assert len(data)<5000
        check_text(name,data)
        return
    assert 180<len(data)<30000 and sha256(data).hexdigest()==ASSETS[name]
    if name.endswith('.png'):
        assert data[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack_from('>II',data,16)==(480,360)
        return
    assert name.endswith('.sb3')
    with ZipFile(BytesIO(data)) as project:
        assert project.testzip() is None and len(project.namelist())==len(set(project.namelist()))
        p=json.loads(project.read('project.json'))
        assert p['extensions']==p['monitors']==[]
        weather=name.startswith('weather-')
        assert [x['name'] for x in p['targets']]==(['Stage','Зонд','Радар','Флажок'] if weather else ['Stage','Шлем','Табличка','Раковина'])
        refs=set()
        prefixes=('data_','control_','motion_','operator_','sensing_','event_','looks_')
        for t in p['targets']:
            assert not t['sounds'] and all(x['opcode'].startswith(prefixes) for x in t['blocks'].values())
            for cos in t['costumes']:
                k=cos['md5ext']
                assert re.fullmatch(r'[a-f0-9]{32}\.svg',k)
                b=project.read(k)
                assert len(b)<10000 and k==md5(b).hexdigest()+'.svg'
                check_text(k,b)
                for q in ET.fromstring(b).iter():
                    assert q.tag.split('}')[-1] in {'svg','rect','circle','path'}
                    assert not any(key.startswith('on') or 'href' in key for key in q.attrib)
                refs.add(k)
        assert set(project.namelist())=={'project.json',*refs}

def validate_archive(n,z,check_text):
    expected=PACKS[n]+['guide.md']
    assert set(z.namelist())=={'README.md',*('solution/'+k for k in expected)}
    check_text('README.md',z.read('README.md'))
    for k in expected:
        name='solution/'+k
        assert z.getinfo(name).file_size<30000
        validate_asset(k,z.read(name),check_text)
