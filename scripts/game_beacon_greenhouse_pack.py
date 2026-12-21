"""Allow the reviewed beacon, vector and greenhouse artifacts."""
from hashlib import sha256
from struct import unpack_from
from xml.etree import ElementTree as ET

ASSETS={'beacons-route-starter.rbxlx': '456df4e34b45d4a730fffdb31e0427f920392dfddf2988221cfddbadc10e652f', 'beacons-route-example.rbxlx': '0f3df3479774396f8dfb5450cd0ace15142b51e1823492f00167457612e9cc41', 'beacons-paths.svg': '5e2ac965be1a1e45dfc48f97354164d5c35ea6ded29f2733a9ea06886cff8ab1', 'beacons-round-starter.rbxlx': 'dc29c2fa90a82c58ad1d1b3d1f89843c96592f58e2dfb75233f592b47306e951', 'beacons-round-example.rbxlx': '6de8d95292ab307a7df8b27a776c19240583a3351fcfbb6629d62cf13db766d1', 'exhibition-icons-starter.svg': 'ee0d69c730f017193cee85d68548f470fb0058203a56b153b59f0eb680445168', 'exhibition-icons-example.svg': '8ca5f12cadbba3e1a3f57b9f624f5b144859348ab5d8dda6efe23c6785416aa2', 'exhibition-icons-preview.png': '8b9259fa3af566866e8d2c2a008fbadc023c54552c1a44f24cb8629b97dd218a', 'greenhouse-v1-starter.rbxlx': 'b7773d8edff19e3b776c663d1c9449ea821150d3eb9056ce8c4e5d7e06a5451d', 'greenhouse-v1-example.rbxlx': '2b45276af563b8912a9723b9efe60db944e3cefec1a9014f7339ea6be9564135', 'greenhouse-v2-starter.rbxlx': '0f7f78274de8f7a5d2ede5e6e8dbdc4e06d9b6da9f7351f096f0c8f7a461e847', 'greenhouse-v2-example.rbxlx': '2c61b6ad54c346e25852f56c2870ce0507f39206e15905c7cd07fdd2ff6cde51', 'greenhouse-v1-comparison.rbxlx': '2b45276af563b8912a9723b9efe60db944e3cefec1a9014f7339ea6be9564135'}
PACKS={54: {'beacons-route-starter.rbxlx': '456df4e34b45d4a730fffdb31e0427f920392dfddf2988221cfddbadc10e652f', 'beacons-route-example.rbxlx': '0f3df3479774396f8dfb5450cd0ace15142b51e1823492f00167457612e9cc41', 'beacons-paths.svg': '5e2ac965be1a1e45dfc48f97354164d5c35ea6ded29f2733a9ea06886cff8ab1', 'beacons-route.server.luau': '4e020b17a7396c0fb03c48ef8af0bcb18a971544a2d79b382695fa07cad7cceb', 'lesson-notice.client.luau': '4ec17d0328f9afc96e7b98672727a6a0b6f07e30454cc377364d8a23e67f0b82', 'guide.md': 'f7dea8a283d65c27cbb43b5d4c5ad806e4a67f96941d9b6402a2f6a4a71bd73c'}, 55: {'beacons-round-starter.rbxlx': 'dc29c2fa90a82c58ad1d1b3d1f89843c96592f58e2dfb75233f592b47306e951', 'beacons-round-example.rbxlx': '6de8d95292ab307a7df8b27a776c19240583a3351fcfbb6629d62cf13db766d1', 'beacons-round.server.luau': '93c430622c9150bf0a03c7c43219a6af5aa7aa29f7624aee04657de410e38ba8', 'beacons-round.client.luau': 'b7f28061028791535a554d4bbcdf58128b6595a7b5dacbc95fbb2ec08e1aecf9', 'guide.md': '75b3ce1a3a279d7ee59fccba42eb9cc3c75e6d177150fa947af4e9219ff23085'}, 56: {'exhibition-icons-starter.svg': 'ee0d69c730f017193cee85d68548f470fb0058203a56b153b59f0eb680445168', 'exhibition-icons-example.svg': '8ca5f12cadbba3e1a3f57b9f624f5b144859348ab5d8dda6efe23c6785416aa2', 'exhibition-icons-preview.png': '8b9259fa3af566866e8d2c2a008fbadc023c54552c1a44f24cb8629b97dd218a', 'guide.md': 'e7fc405bda590d24164a8cfa177daa7f986c78b58b4b6b0e558cc515173fc68a'}, 57: {'greenhouse-v1-starter.rbxlx': 'b7773d8edff19e3b776c663d1c9449ea821150d3eb9056ce8c4e5d7e06a5451d', 'greenhouse-v1-example.rbxlx': '2b45276af563b8912a9723b9efe60db944e3cefec1a9014f7339ea6be9564135', 'greenhouse-v1.server.luau': '34df0c200403b34edf7ff426b4d2324112203c4f7793512ead5f3d909d819cf3', 'lesson-notice.client.luau': '4ec17d0328f9afc96e7b98672727a6a0b6f07e30454cc377364d8a23e67f0b82', 'guide.md': '5f60952e46ffd61710366f28ef1bb8c49e47c572938d8b207ee9909b339ed564'}, 58: {'greenhouse-v2-starter.rbxlx': '0f7f78274de8f7a5d2ede5e6e8dbdc4e06d9b6da9f7351f096f0c8f7a461e847', 'greenhouse-v2-example.rbxlx': '2c61b6ad54c346e25852f56c2870ce0507f39206e15905c7cd07fdd2ff6cde51', 'greenhouse-v1-comparison.rbxlx': '2b45276af563b8912a9723b9efe60db944e3cefec1a9014f7339ea6be9564135', 'greenhouse-v2.server.luau': '58b1ecb36e3ad10180128d8cd237aa6f67cc5c7ba4c061729a5bfa775b21c2ab', 'lesson-notice.client.luau': '4ec17d0328f9afc96e7b98672727a6a0b6f07e30454cc377364d8a23e67f0b82', 'greenhouse-v1.server.luau': '34df0c200403b34edf7ff426b4d2324112203c4f7793512ead5f3d909d819cf3', 'guide.md': '4ac7f9a6819ac0c31e9a231d9f0b1dbb963fd93386496f6a3ad1a91d71254fc3'}}
NATIVE_CLASSES={'Workspace','ServerScriptService','Script','StarterPlayer','StarterPlayerScripts','LocalScript','Model','Part','SpawnLocation','ProximityPrompt','ReplicatedStorage','RemoteEvent'}

def validate_asset(name,data,check_text):
    assert 20<len(data)<40000 and sha256(data).hexdigest()==ASSETS[name],name
    if name.endswith('.png'):
        assert data[:16]==bytes.fromhex('89504e470d0a1a0a0000000d49484452')
        assert unpack_from('>2I',data,16)==(960,420)
        assert data[-12:]==bytes.fromhex('0000000049454e44ae426082')
        return
    check_text(name,data)
    root=ET.fromstring(data)
    if name.endswith('.svg'):
        assert root.tag=='{http://www.w3.org/2000/svg}svg'
        assert all(el.tag.rsplit('}',1)[-1] in {'svg','title','g','rect','text','path','circle','polyline'} for el in root.iter())
        if name.startswith('exhibition-icons'):
            assert {el.get('id') for el in root.iter() if (el.get('id') or '').startswith('sign-')}=={'sign-1','sign-2','sign-3'}
        return
    assert root.tag=='roblox' and root.get('version')=='4'
    assert all(el.get('class') in NATIVE_CLASSES for el in root.iter('Item'))
    hooks=[el for el in root.iter('Item') if el.get('class') in ('Script','LocalScript')]
    if name.endswith('-starter.rbxlx') and name!='greenhouse-v2-starter.rbxlx':
        assert not hooks
    else:
        assert {hook.get('class') for hook in hooks}=={'Script','LocalScript'} and len(hooks)==2
        for hook in hooks:
            src=hook.findtext('Properties/string[@name="Source"]').encode()
            assert any(src_hash==sha256(src).hexdigest()
                       for p in PACKS.values() for f,src_hash in p.items() if f.endswith('.luau'))
            assert not any(token in src for token in (b'OnServerEvent',b'FireServer',b'loadstring',b'HttpService'))

def validate_archive(n,z,check_text):
    p=PACKS[n]
    assert set(z.namelist())=={'README.md',*('solution/'+f for f in p)}
    check_text('README.md',z.read('README.md'))
    for name,h in p.items():
        data=z.read('solution/'+name)
        assert sha256(data).hexdigest()==h
        if name in ASSETS:
            validate_asset(name,data,check_text)
        else:
            check_text(name,data)
            if name.endswith('.luau'):
                assert not any(token in data for token in (b'OnServerEvent',b'FireServer',b'loadstring',b'HttpService',b'TeleportService',b'DataStoreService',b'http://',b'https://'))
