"""Constrain the single Scratch lesson 05 example to its original image dimensions and simple blocks."""
from zipfile import ZipFile
from io import BytesIO
from hashlib import md5
from xml.etree import ElementTree as ET
import json,re

def png_size(data,w,h):
    assert data.startswith(bytes.fromhex('89504e470d0a1a0a'))
    assert data[12:16]==b'IHDR' and len(data)<5000
    assert (int.from_bytes(data[16:20],'big'),int.from_bytes(data[20:24],'big'))==(w,h)

def validate_sensor(data,check_text):
    with ZipFile(BytesIO(data)) as z:
        names=z.namelist()
        assert len(names)==len(set(names))==6 and z.testzip() is None
        check_text('project.json',z.read('project.json'))
        p=json.loads(z.read('project.json'))
        assert p['extensions']==p['monitors']==[]
        stage,target=p['targets']
        assert stage['isStage'] and not target['isStage'] and not stage['blocks']
        assert not stage['sounds'] and not target['sounds']
        assert [target[k] for k in ('x','y','size')]==[0,0,400]
        blocks=target['blocks']
        assert {k:b['opcode'] for k,b in blocks.items()}=={
           'flag':'event_whenflagclicked','zero':'looks_switchcostumeto','zero-menu':'looks_costume',
           'key':'event_whenkeypressed','next':'looks_nextcostume'}
        assert blocks['flag']['next']=='zero' and blocks['zero']['inputs']['COSTUME']==[1,'zero-menu']
        assert blocks['zero-menu']['fields']['COSTUME']==['Сигнал 0',None]
        assert blocks['key']['next']=='next' and blocks['key']['fields']['KEY_OPTION']==['space',None]
        assert [c['name'] for c in target['costumes']]==[f'Сигнал {i}' for i in range(4)]
        assets=[c['md5ext'] for c in stage['costumes']+target['costumes']]
        assert len(assets)==5 and set(names)=={'project.json',*assets}
        frame_data=[]
        for i,name in enumerate(assets):
            assert re.fullmatch(r'[a-f0-9]{32}\.(svg|png)',name)
            b=z.read(name)
            assert md5(b).hexdigest()+('.png' if i else '.svg')==name
            if i:
                png_size(b,24,24)
                frame_data.append(b)
                assert [target['costumes'][i-1][k] for k in ('rotationCenterX','rotationCenterY')]==[12,12]
            else:
                check_text(name,b);e=ET.fromstring(b)
                assert e.get('width')=='480' and e.get('height')=='360'
                assert all(n.tag.split('}')[-1] in {'svg','rect','circle','path'} for n in e.iter())
        return frame_data
