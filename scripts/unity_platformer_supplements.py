"""Only lessons 21–24: standalone C# and visual models beside immutable originals."""
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

APPROVED = {
    'unity-development-drive-1kF9-Gs-JEIGLCEVBfyOJ7xRYOm1lBF0e': [21, 'aee3be7be8d5585573ad64cfa9f2680539331f29126bb5665c2fe416b4f358e5', '988e95b2cb6663baca946d09cd079b79126c9640a17a49054a2f68c952464931', '44a4b8681bc843c2526a4031472ec2bba4ebb68880e0228fbf19f2126930fe25', 'a716ea5621217367bfc18c6343ed6b2d283b2d92e3376f69778790c52a4e8e4b', 'c9f53c353f0480af48d937711258de21ee21f6fa67f056a4e36f33744bbd00ca', 'LandingStateRules.cs', ['LandingAnimatorBridge.cs', 'LandingStateRules.cs']],
    'unity-development-drive-1pHAolpfOFixhwcx2dZ3BaUbuCdRW8y8C': [22, 'd8060473af629a3ae60d5f00873f19118d69a747203e5d5fc3e9d25b1c089a10', 'd112f1804555c54cb1dd217c844372149dbd17c83ccb847de30a2af29f9e776c', '78b471b00205316005f82c6647ebb14dbbb6441da02066fba15de46ffbb76fda', '2ac99e84fcbdf7330e7ec14077128c43d075f98af62703a5994ccbc23708ba0b', '05083f647c3bdb1edaa96faef43209012cf77e1ef6a14ee69f35d2a2e7517cfe', 'RelayRoundRules.cs', ['RelayPlayer.cs', 'RelayReturnZone.cs', 'RelayRoundRules.cs', 'RelayToken.cs']],
    'unity-development-drive-1p6BCg-_fr5sGo1ICnCEhb3N7PYM20w4c': [23, '00b319b5b4c91041cf2dfd2a65033b7dd3ff2da39171ddb81a1a3c285b57d724', '5e2b55957c198d08e252ce4ec7da75aa7898323856070212c601b2c51c1c6536', 'bf483a14b034bfe450c9c674dbfa228d72b1d78595c47950b778208076c1b302', '27cb485292df0c2625aed10e810ea979f3410c0cb3aeca4ba41598ac8eaeecec', 'e7ea69e684546c4fcc8d9f37242250b9585609d1d99c8e0438eb85091b943620', 'PatrolClock.cs', ['PatrolClock.cs', 'PatrolRoomSprite.cs']],
    'unity-development-drive-1XBfBRAxxlA0AiqhF_5BObX2K90nqDBP9': [24, '98a4d82ed3f5b01aeafcc02eb705644b6cdc79e9b1e4cd33ab1c7dd5e87931eb', '47114bb9bc3c7f4fe82ee07789a57deb05f9eec43c4e65441b977291fe32114f', 'b5e614bef98f3a17530f03fea12568067324cc1a6a49a1985fab697e337b0aaf', 'f1442972dc88671b75af6b6c24dc51740ea380b9449924d8d4f5ebd733820d09', 'b7336af3142a762dcc6394967b07049447d22e5b55ced805934d575cc3d2f2b5', 'ColourBoardRules.cs', ['ColourBoard.cs', 'ColourBoardRules.cs']],
}


def validate_unity_platformer_supplements(local, check_text, lessons):
    supplements = json.loads(Path('src/unity-platformer-supplements.json').read_text('utf8'))
    assert set(supplements) == set(APPROVED)
    archives, assets = set(), set()
    pack = json.loads(local('lesson-packs/unity-05.json').read_text('utf8'))['lessons']
    for lesson_id, config in supplements.items():
        n, condition_sha, original_sha, source_sha, lab_sha, code_sha, code_name, scripts = APPROVED[lesson_id]
        folder = f'lesson-packs/unity-05/{n}/'
        assert lessons[lesson_id]['courseId'] == 'unity-development'
        assert config == {
            'condition': folder+'project.md',
            'original': folder+'project-solutions.zip',
            'source': folder+f'unity-lesson-{n}-editable-source.zip',
            'lab': folder+f'unity-lesson-{n}-browser-lab.html',
            'code': folder+code_name,
        } | ({'peacefulAlternative': True} if n == 24 else {})
        assert sum(a['taskPath'] == config['condition'] and a['projectPath'] == config['original'] for a in pack[lesson_id]['projects']) == 1
        assert sha256(local(config['condition']).read_bytes()).hexdigest() == condition_sha
        original, source, lab, code = (local(config[k]) for k in ('original','source','lab','code'))
        assert sha256(original.read_bytes()).hexdigest() == original_sha
        assert sha256(source.read_bytes()).hexdigest() == source_sha
        html, source_code = lab.read_bytes(), code.read_bytes()
        assert sha256(html).hexdigest() == lab_sha and len(html) < 8000
        assert sha256(source_code).hexdigest() == code_sha
        check_text(lab.name, html)
        assert b"default-src 'none'" in html and b"connect-src 'none'" in html
        assert html.count(b'<script>') == html.count(b'</script>') == 1
        assert not re.search(br'<(?:iframe|form|object|embed)\b|<script\s|\b(?:src|href)\s*=', html, re.I)
        with ZipFile(original) as before, ZipFile(source) as added:
            prefix = f'solution/Assets/MagistrOrbit/L{n}/'
            approved_members = ['README.md', 'solution/browser-lab.html', 'solution/КАК-ОТКРЫТЬ.md', *(prefix+s for s in scripts)]
            assert set(added.namelist()) == set(approved_members) and len(added.namelist()) == len(approved_members)
            assert all(0 < member.file_size < 8000 for member in added.infolist())
            assert before.namelist() == ['README.md'] and added.testzip() is None
            assert added.read('README.md') == before.read('README.md')
            assert added.read('solution/browser-lab.html') == html
            assert added.read(prefix+code_name) == source_code
            guide = added.read('solution/КАК-ОТКРЫТЬ.md')
            check_text('КАК-ОТКРЫТЬ.md', guide)
            assert 'не проверен' in guide.decode('utf8').lower()
            for script in scripts:
                data = added.read(prefix+script)
                check_text(script, data)
                assert f'namespace Magistr.UnityL{n}'.encode() in data
        archives.add(source)
        assets.update({lab,code})
    return archives, assets
