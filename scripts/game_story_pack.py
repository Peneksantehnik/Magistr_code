"""Allow the reviewed school story, scanner, schedule and montage artifacts."""
from hashlib import sha256
from struct import unpack_from
from xml.etree import ElementTree as ET

ASSETS={'dock-trail-starter.rbxlx': '3d32f50ba16129797bb55db4b52681374166debdb3cdd760e05cac533b3cbd13', 'dock-trail-example.rbxlx': '632dd8a9be7653fdf59f79337c93f4fb0d20f33f4179dd86053e599442372562', 'gallery-guide-starter.rbxlx': '1cfa2bc8bdac413cc22da665503cfb9be55ae71353303b095158dfc0a78e82fd', 'gallery-guide-example.rbxlx': '6723f18a5c804d2b71f50e2b632553663051587b316e246b9838f27b07754555', 'model-scan-starter.rbxlx': '4995ab366c00423cc0908819dcc512335fc905f5ced91493fe5e7ea614d55446', 'model-scan-example.rbxlx': '738f0953747dde44758dc50c9e706f40fbcd230a15a7a75d150fb85edb9e07a9', 'schedule-board-starter.rbxlx': '262995f259d0979ea298315f1a4b0229e5c60f87cb539a5119e64f82f200b4e2', 'schedule-board-example.rbxlx': '21c1026a231bfd6c5681e248d044d39486e4327dbb45e76d1f3f137c574e0897', 'cards-example.mp4': '9ce98fc1ce07f808289279fba18f34c0c8ea2e3ca1ad34b44d780a550c53326c', 'card-a.png': 'df85ed5a8af206ccf3328024051ed05f20985de47556ab2dbee4049391d48357', 'card-b.png': '419c10d5dc6d353f0b259908c3fe1ef43ddf0f706d1a9cb09cfdbefa6db027af', 'card-c.png': '7cae030b7ce027d03ba6b127f8a2633bfa7d257af076d672eb516802e6e04733'}
PACKS={49: {'dock-trail-starter.rbxlx': '3d32f50ba16129797bb55db4b52681374166debdb3cdd760e05cac533b3cbd13', 'dock-trail-example.rbxlx': '632dd8a9be7653fdf59f79337c93f4fb0d20f33f4179dd86053e599442372562', 'dock-trail.server.luau': '5d0b71f5cad50fffccacf074c1dd4fb5cda3cf99a531bba3b6ed29ea1e9f8f80', 'lesson-notice.client.luau': '4ec17d0328f9afc96e7b98672727a6a0b6f07e30454cc377364d8a23e67f0b82', 'guide.md': '2beaaa253c0bc76f6c8fb5b92ad131907a0bc13dd7bb60481adce389a295489a'}, 50: {'gallery-guide-starter.rbxlx': '1cfa2bc8bdac413cc22da665503cfb9be55ae71353303b095158dfc0a78e82fd', 'gallery-guide-example.rbxlx': '6723f18a5c804d2b71f50e2b632553663051587b316e246b9838f27b07754555', 'gallery-guide.server.luau': '41d6f1cbcdde9cdb4390a18da1f69cfc74a81f4938540a0a4a0dd07b09c4f48c', 'gallery-dialog.client.luau': 'a3d66097767ebc3dcb4120745dabcef298c664ca4990b83076729b9d10ab265e', 'guide.md': '0babedcb09e7fc9e20d1e4d4086821c79e21d2e7abbae0fef549fa790f758e3b'}, 51: {'model-scan-starter.rbxlx': '4995ab366c00423cc0908819dcc512335fc905f5ced91493fe5e7ea614d55446', 'model-scan-example.rbxlx': '738f0953747dde44758dc50c9e706f40fbcd230a15a7a75d150fb85edb9e07a9', 'model-scan.server.luau': 'dc425ce9a6cce28c14c769d341ba95103068cd6c576e505d92780b813ca068c6', 'lesson-notice.client.luau': '4ec17d0328f9afc96e7b98672727a6a0b6f07e30454cc377364d8a23e67f0b82', 'guide.md': 'e95bc1e605ced1af22bd7955d0512da91550b94dbe3c13b35c6c2370b78713f5'}, 52: {'schedule-board-starter.rbxlx': '262995f259d0979ea298315f1a4b0229e5c60f87cb539a5119e64f82f200b4e2', 'schedule-board-example.rbxlx': '21c1026a231bfd6c5681e248d044d39486e4327dbb45e76d1f3f137c574e0897', 'schedule-board.server.luau': '90f563a8439f3d7f6621155d30b7958b2d87728e744d69fc38bbd2b52c180f79', 'lesson-notice.client.luau': '4ec17d0328f9afc96e7b98672727a6a0b6f07e30454cc377364d8a23e67f0b82', 'guide.md': 'f94037da5d56986b2173bae8be7229dda1cab86b3226bd147c7e75663363e3ac'}, 53: {'cards-example.mp4': '9ce98fc1ce07f808289279fba18f34c0c8ea2e3ca1ad34b44d780a550c53326c', 'assets/A.png': 'df85ed5a8af206ccf3328024051ed05f20985de47556ab2dbee4049391d48357', 'assets/B.png': '419c10d5dc6d353f0b259908c3fe1ef43ddf0f706d1a9cb09cfdbefa6db027af', 'assets/C.png': '7cae030b7ce027d03ba6b127f8a2633bfa7d257af076d672eb516802e6e04733', 'card-timeline-starter.mlt': 'e0b17935e734843e2f14889ff055fb99dd40e21a77c299b10b29bedca53e79ce', 'card-timeline-example.mlt': '1d6e88f3094462c2083952eccc5793a4b09b09206c7de8c13839c9865c985359', 'assets/opening.svg': '95347b196ed647e81ec1ecd524bf41924256e3e428c3fd3d053e55abba429f13', 'assets/opening.png': '49fbcbd5d5830c4ce90ba93d2be426bc4e2fbce3e12054751924b2bb7ceaa85c', 'assets/closing.svg': 'a748b505401251aae0d14e1d35521dba72f3ef629384329e537babc5983a847f', 'assets/closing.png': '71aef5c2e6f2c790e1657355dbd5fd0acb71a796486f79937aa978c8a982f782', 'guide.md': '69a5ec54bab40b3207d07b49fcd8943076c22e386e612407c472689b3d56178f'}}
NATIVE_CLASSES={'Workspace','ServerScriptService','Script','StarterPlayer','StarterPlayerScripts','LocalScript','Model','Folder','Part','SpawnLocation','ProximityPrompt','ReplicatedStorage','RemoteEvent','StarterPack','Tool','WeldConstraint'}

def validate_asset(name,data,check_text):
    assert 20<len(data)<100000 and sha256(data).hexdigest()==ASSETS[name],name
    if name.endswith('.mp4'):
        assert name=='cards-example.mp4' and data[4:8]==b'ftyp' and b'moov' in data
        return
    if name.endswith('.png'):
        assert data[:16]==bytes.fromhex('89504e470d0a1a0a0000000d49484452')
        assert unpack_from('>2I',data,16)==(1280,720)
        assert data[-12:]==bytes.fromhex('0000000049454e44ae426082')
        return
    check_text(name,data)
    root=ET.fromstring(data)
    assert root.tag=='roblox' and root.get('version')=='4'
    assert all(el.get('class') in NATIVE_CLASSES for el in root.iter('Item'))
    assert root.find('./Item[@class="ReplicatedStorage"]/Item[@class="RemoteEvent"]') is not None
    hooks=[el for el in root.iter('Item') if el.get('class') in ('Script','LocalScript')]
    if name.endswith('-starter.rbxlx'):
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
        if n==53 and name in ('assets/A.png','assets/B.png','assets/C.png'):
            validate_asset('card-'+name.rsplit('/',1)[1].lower(),data,check_text)
        elif name in ASSETS:
            validate_asset(name,data,check_text)
        elif name.endswith('.png'):
            assert unpack_from('>2I',data,16)==(1280,720)
        else:
            check_text(name,data)
            if name.endswith('.mlt'):
                root=ET.fromstring(data)
                assert root.tag=='mlt' and root.get('title')=='Shotcut'
                assert [v.text for v in root.findall('./producer/property[@name="resource"]')]==['#000000','assets/A.png','assets/B.png','assets/C.png','assets/opening.png','assets/closing.png']
                assert len(root.findall('tractor/track'))==3
            if name.endswith('.luau'):
                assert not any(token in data for token in (b'OnServerEvent',b'FireServer',b'loadstring',b'HttpService',b'TeleportService',b'DataStoreService',b'http://',b'https://'))
