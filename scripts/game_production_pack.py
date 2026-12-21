"""Allow the four reviewed artifacts for CAD, posters and Roblox production practice."""
from hashlib import sha256
from struct import unpack_from
from xml.etree import ElementTree as ET

ASSETS={'route-marker.stl': '37337daba3a03f2e13d186252fdad61e844ea3bcf759bd8290f3f7fe377602b1', 'route-marker.scad': 'df5eb80705763e3c090493df1be31fb502b62b05628ea9555f7f93a6f6c7ceae', 'marker-projections.svg': '9b112e9ca2012a833821bf7ba283f126f760291d0ac66d4753e7337874093158', 'marker-blank.svg': '57b4ac50746e1ec68c1ba0a984604df0a840ed961f1b1615f81850d358a36d9e', 'archive-night-starter.rbxlx': '6a3adae4344e6fb9f500bfb5746bef3a982908d9acd99be6dd7769560d4e86fe', 'archive-night-example.rbxlx': '242aec7e2e25e82a6dbdf5d5bece6972b975f34fc96c8dcdf5355145ebf1644a', 'archive-score.server.luau': '0b1329976b355dab6e2dc5f1d178e796f573913fe0108ff17c50447c84ce1ca9', 'puzzle-night-square.png': '93a817ce3d2dee00e64d77bec5fca2c89327e4f6dcc91004addbcbec1a473b57', 'puzzle-night-portrait.png': 'fa24de050afb92dcdf9f2aa9d3df5a9f8d6c46df6dd24e2f1320a7dad1c72149', 'puzzle-night-square.svg': 'd780a3e2df88464eaf315009754ac450e4458f3ce5458956b6a8a4b436f5d158', 'puzzle-night-portrait.svg': '844538b9b4513cd0a4b58b595042da1eaa395ec8ce5057194e391d2cdf43176a', 'courier-run-starter.rbxlx': 'ad8b18554e7a5aa72822f9b37666ce5ad5490fbb94c8c7bb9545b29e20a62fe4', 'courier-run-example.rbxlx': '5df552d3e212cdfe7a00aaa755077ac64b74f35604e9d4f4e3b9b15806385f93', 'courier-boost.server.luau': '1677d1aaf836b4285fced2632170c283b119d12f652831fadf70f4ecf2789386'}
PACKS={43: (['route-marker.stl', 'route-marker.scad', 'marker-projections.svg', 'marker-blank.svg', 'guide.md'], '0045c2190f055b198875809032ec0ef85806f99581f0da76812d2c383bed0ef4'), 46: (['archive-night-starter.rbxlx', 'archive-night-example.rbxlx', 'archive-score.server.luau', 'guide.md'], 'cd81ce32bc933796db9a0bdcce3deb21ba465616ee225a864f8640459d4f1e04'), 47: (['puzzle-night-square.png', 'puzzle-night-portrait.png', 'puzzle-night-square.svg', 'puzzle-night-portrait.svg', 'guide.md'], 'e7543aef9929d708439a69edb0984303a1fa20c59f8814858cd447d06ea1a878'), 48: (['courier-run-starter.rbxlx', 'courier-run-example.rbxlx', 'courier-boost.server.luau', 'guide.md'], '8074d66111ed621a253f27ff2e2fd645d77d429f9a60bd2924deb51442079db6')}
PNG_SIZES={'puzzle-night-square.png':(1080,1080),'puzzle-night-portrait.png':(1080,1350)}

def validate_asset(name,data,check_text):
    assert 20<len(data)<100000 and sha256(data).hexdigest()==ASSETS[name],name
    if name.endswith('.stl'):
        assert name=='route-marker.stl' and len(data)==17084
        count=unpack_from('<I',data,80)[0]
        assert count==340 and len(data)==84+50*count
        vertices=[unpack_from('<3f',data,84+50*i+12+12*j) for i in range(count) for j in range(3)]
        assert tuple(min(v[i] for v in vertices) for i in range(3))==(-15,-10,0)
        assert tuple(max(v[i] for v in vertices) for i in range(3))==(15,10,23)
        return
    if name.endswith('.png'):
        assert data[:16]==bytes.fromhex('89504e470d0a1a0a0000000d49484452')
        assert unpack_from('>2I',data,16)==PNG_SIZES[name]
        assert data[-12:]==bytes.fromhex('0000000049454e44ae426082')
        return
    check_text(name,data)
    if name.endswith('.rbxlx'):
        root=ET.fromstring(data)
        assert root.tag=='roblox' and root.get('version')=='4'
        assert all(el.get('class') in {'Workspace','Model','Part','SpawnLocation','ProximityPrompt','ServerScriptService','Script'} for el in root.iter('Item'))
        scripts=root.findall('./Item[@class="ServerScriptService"]/Item[@class="Script"]')
        if name.endswith('-starter.rbxlx'):
            assert not scripts and len(list(root.iter('Item')))>5
        else:
            script,=scripts
            text=script.findtext('Properties/string[@name="Source"]').encode()
            file='archive-score.server.luau' if name.startswith('archive-night') else 'courier-boost.server.luau'
            validate_asset(file,text,check_text)
    if name.endswith('.svg'):
        root=ET.fromstring(data)
        assert root.tag=='{http://www.w3.org/2000/svg}svg' and len(root.findall('.//{http://www.w3.org/2000/svg}text'))>=4
        assert all(el.tag.rsplit('}',1)[-1] in {'svg','title','g','rect','text','path','circle'} for el in root.iter())
        if name.startswith('puzzle-night-'):
            assert all(x.encode() in data for x in ('НОЧЬ','ГОЛОВОЛОМОК','7 ИЮНЯ','17:30','ЗАЛ 4','К стойке регистрации','#4ae1c2','#ffd078'))
    if name.endswith('.luau'):
        assert b'game:GetService("Players")' in data and b'Triggered:Connect' in data
        assert not any(kw in data for kw in (b'require(',b'loadstring',b'HttpService',b'TeleportService',b'DataStoreService',b'http://',b'https://'))
    if name.endswith('.scad'):
        assert b'difference()' in data and b'hole_d = 3;' in data

def validate_archive(n,z,check_text):
    names,guide=PACKS[n]
    assert set(z.namelist())=={'README.md',*('solution/'+n for n in names)}
    check_text('README.md',z.read('README.md'))
    for name in names:
        data=z.read('solution/'+name)
        if name=='guide.md':
            check_text(name,data)
            assert sha256(data).hexdigest()==guide and len(data)<10000
        else:
            validate_asset(name,data,check_text)
