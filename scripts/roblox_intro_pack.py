"""Allow only these reviewed Roblox teaching samples at the four project routes."""
from hashlib import sha256
from xml.etree import ElementTree as ET

ASSETS={'entry-station-starter.rbxlx': '1a2791889f9988f401f73e8f6fe79506d224ee86a0870913a0e9d6f5ad88585a', 'entry-station-example.rbxlx': '8820a73de6a3a585c6d65f622efe3649e5385921cf031865d7034d378680148f', 'entry-station-plan.svg': 'dd45af3a75995e865691275161b0af7bbbfbd66940ffce8512050ffd99f60ed3', 'gap-bridge-starter.rbxlx': 'fb2515de1b809a61ef7463a66e6d93c46a480e0e3bec1be4e4e3d70550789e9d', 'gap-bridge-example.rbxlx': '9be76b1cdc09822e6eea8271a85044314308375d8d5c988eedccad4b744024d0', 'gap-bridge-plan.svg': '447eaf6a7b7cc63cf33fd0c116bd9fa184695f57df39fa89650f61fbad1b5640', 'station-sensor-starter.rbxlx': '9ec197ee26d1f6e235a88761f2915524da55f8e1e28ac66e27b2c98964a3527e', 'station-sensor-example.rbxlx': '78ed13c5a8f99c88c912e8700dc126ac3d63eddfd83c545f339b2106c76305fe', 'station-sensor-plan.svg': 'cb8b0f1053ffb57bd634dc8a874cca29f450c890c570b81e145c95f37de0b1f5', 'ravine-plan.svg': '1d3459e0aa355aced6072166be60e65add0884d70989cbbd5df125b531d3226b', 'ravine-terrain.luau': '1f1be944ac38bc03c6abc7e4592bc9f859f981d2da39de67c07c26e3f270fc67'}
PACKS={39: (['entry-station-starter.rbxlx', 'entry-station-example.rbxlx', 'entry-station-plan.svg', 'guide.md'], 'b8c03cf9a63d1497a80c94874cf208c5cd2eb3fb443e44a5ce629b3cc1e068c9'), 40: (['gap-bridge-starter.rbxlx', 'gap-bridge-example.rbxlx', 'gap-bridge-plan.svg', 'guide.md'], 'ca6d1426917c9480f2655a7ae7d25b28a5eb513d4e5ac9b8bac0b680d11ae15f'), 41: (['station-sensor-starter.rbxlx', 'station-sensor-example.rbxlx', 'station-sensor-plan.svg', 'guide.md'], '0c31b25f4a42bc6b831e2154dd832ca161dd3df03710036bc4885cffbc05057b'), 42: (['ravine-plan.svg', 'ravine-terrain.luau', 'guide.md'], '80f3ddc3f4511505728ed48504e13bceb35158194ccfe09054575af7acde2e11')}

def validate_asset(name,data,check_text):
    check_text(name,data)
    assert 20<len(data)<30000 and sha256(data).hexdigest()==ASSETS[name],name
    if name.endswith('.rbxlx'):
        root=ET.fromstring(data)
        assert root.tag=='roblox' and root.get('version')=='4'
        workspace,=root.findall('./Item')
        assert workspace.get('class')=='Workspace'
        assert all(el.get('class') in {'Workspace','Model','Part','SpawnLocation'} for el in workspace.iter('Item'))
        assert {prop.get('name') for prop in root.iter() if prop.get('name')}<={'Name','NeedsPivotMigration','Anchored','CFrame','CanCollide','Color3uint8','size','shape','Duration','Enabled','Neutral'}
        for part in workspace.iter('Item'):
            if part.get('class') in {'Part','SpawnLocation'}:
                refs=part.find('Properties')
                assert refs.findtext('bool[@name="Anchored"]')=='true'
                assert refs.find('Vector3[@name="size"]') is not None
    if name.endswith('.svg'):
        root=ET.fromstring(data)
        assert root.tag=='{http://www.w3.org/2000/svg}svg' and len(root.findall('.//{http://www.w3.org/2000/svg}text'))>=5
        assert all(el.tag.rsplit('}',1)[-1] in {'svg','title','g','rect','text','path','circle'} for el in root.iter())
    if name.endswith('.luau'):
        assert name=='ravine-terrain.luau'
        assert all(kw in data for kw in (b'ReadVoxels',b'GetDescendants',b'FillBlock',b'IsStudio',b'IsRunning'))
        assert not any(kw in data for kw in (b'require(',b'loadstring',b'HttpService',b'Terrain:Clear',b'http://',b'https://'))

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
