"""Only lessons 13–20: alternative C# sources and offline model beside immutable original."""
from hashlib import sha256
import json
from pathlib import Path
from struct import unpack
from xml.etree import ElementTree as ET
import re
from zipfile import ZipFile

APPROVED = {
    'unity-development-drive-19Ziosa0KUJQ1GK1jze2omLLmC4LrvNov': [13, 'b919b80e3cfe02b97facab3c98ed128a4d478ed794244669e6666e5fd129c310', '6065ea566b726fbf50596e442f90780f2e403f70e0f00d9ecf87cd8522c1f89e', '68a9daa5dc35f7fe1ca7f443a691ea8c3923bf88454776cb4ce3bf4a49dea814', '23ced1a5ebb5fe5a853e3bcb258105513ea4ea77efcbc119305feb8d64bb81bd', ['OrbitHudBehaviour.cs', 'OrbitHudRules.cs', 'OrbitScoreToken.cs']],
    'unity-development-drive-1oRUgzsyBXoTjZO5jcxRnfCkWGHAY61aD': [14, 'c6c41d1238633fd2ba897343f266eb0f700c2d8c75aa6077052e59d86b2f513f', '60abe193d2d19bc0524741e058278d0deac4b4afce22eec9c06e3bd36c05d4bf', 'c7849b9b0b3588d7c30bb5565f798f5c18a9554b49736a746156447394581fff', 'ed94300e35d3dff57ff710c6ebcd0e0a5b931dc8f89f522bbf4420842f3e8f3b', ['OrbitTrackMark.cs', 'OrbitTrackRules.cs', 'OrbitTrackSpawner.cs', 'OrbitTrackTrail.cs']],
    'unity-development-drive-1FsVlJn8uXRPmTMktGGjyaxPmpHjV0KTG': [15, 'e87da1b1f44e812c09992a830978dcb420988bdd8a8159988ebaa7c0c52c6c8c', '978e38c783d1fdbc618b85fce7b166f373b8aeb67f61751393f01a5facbf2248', 'e0e972f98dbc59ffe2ab90b7cf292e870ab8ff30f095545d71ebdf87bd3df00a', '9f9d54d7b76bd1ab3fd6c87de4ee0b13c901ec104a8e8e8a0c897e8d1bdebc6a', ['OrbitSceneFlow.cs', 'OrbitSceneRules.cs']],
    'unity-development-drive-1a7RM04PRYQWDJ-j8Vzx-m_vSpumyk9gF': [16, '6ca3450b6d24a78b64f0923530aa1ff8ac55d1f15b0fdc0b40080d16ecf19940', 'eb72b04d206abe9663c553394aa28e8576a5e336323223570fe3a45a91ad6eaa', '43449b58f96b28512fa5db82ab9de6f842775574f735c46a2af82fec05324912', 'e4bf8198cc9d5d826cf768f52c637697a01cbe368b93034c08822b7bca5d3b5b', ['OrbitModulePickup.cs', 'OrbitModuleRules.cs', 'OrbitModuleSpawner.cs', 'OrbitModulesBehaviour.cs']],
    'unity-development-drive-103NGmPjDqLxpQ_W0NiESO6xF1sGeNL38': [17, '4bdba852b91d1b82c6e01cd7f9d3511e99f7208b57649b611158b883db90b116', 'df7a177f8e717138000bacd3b356ded3036f15325c5e7fc32089100e1e38f542', '0cc70d5dd1bc7e777c2c8e97d582a55143e81dfcd7f5df7a799a99abf190c840', '3371362bf854621b0b207833a346db823c96cbdcf702219e3e2edc9d3c4a4cee', ['Program.cs', 'SeatPlan.cs']],
    'unity-development-drive-1oOWOXGITTWOri7Ggw24NS8AFswaLetN2': [18, '566e25e9d189c94f010a34290cee45c357a3fb1bdd5d0369f696acd1e0684460', '7a67accb23d8815f34c710b46a947c3276a92a3d7c846287ae81d1c71d2cc0e0', '25fe49320953166892f89eac25a1ab9d372ff3e06449bf5df1b88a3dd4bc68c9', '819cfcaa0600c53625344b06c970ceb03983415c20b18c45d8275a4a78813092', ['BridgeJumpRules.cs', 'BridgePlayer.cs']],
    'unity-development-drive-1fuVlGynCm2cphXhKG-rzuU8l4rR2imHF': [19, 'd3d9001a11b5f6d18fa7f7ba982a2728e1415870dfe0b5b898313e215ce13b0c', '9c8cf24fecae14f9cce3ca9a39568fa9519ec211faafcdc500200d7cb5c85e65', '43880d069c105476fab26b9768706e526244015441eee21fe97b06d7c77b6a11', '0fc9cd1c676be1a60cefe77153c8fe4e09843fbcc8f6a690aef2a4051e6290dd', ['TerraceLayout.cs', 'TerraceTilemapSeed.cs']],
    'unity-development-drive-1g2AsrHnz_0VoqH6200awWLx2feVioPzY': [20, '2b564db0f91e419dfbf0c33db09e7ee047ba185c4338c92d2bfeffccddb3afdf', 'ddb6b3cd1eb4db1795faf9440b5de1d7757b7a7d0aa14a4cc0c92bb61856ecc1', 'ec4446c445a20bec1af3bec3f30419c15cdf401548dcb1c0438989bc9f4f4a1d', '6262ad7c2147bc5e96a297f45d4f8eaa110e9fdfba48b3c79bb7729920b968a9', ['StationCameraPreview.cs', 'Editor/StationClipBuilder.cs', 'StationTiming.cs']],
}

SPRITES = {
    18: {'bridge-player-96x32.png': (96,32)},
    19: {'terrace-tiles-64x16.png': (64,16)},
    20: {'station-idle-96x32.png': (96,32), 'station-lantern-64x32.png': (64,32)},
}


def validate_unity_project_supplements(local, check_text, lessons):
    supplements = json.loads(Path('src/unity-project-supplements.json').read_text('utf8'))
    assert set(supplements) == set(APPROVED)
    archives, labs = set(), set()
    for lesson_id, config in supplements.items():
        n, condition_sha, original_sha, source_sha, lab_sha, scripts = APPROVED[lesson_id]
        block = 'unity-03' if n < 16 else 'unity-04'
        folder = f'lesson-packs/{block}/{n}/'
        assert lessons[lesson_id]['courseId'] == 'unity-development'
        assert config == {
            'condition': folder+'project.md',
            'original': folder+'project-solutions.zip',
            'source': folder+f'unity-lesson-{n}-editable-source.zip',
            'lab': folder+f'unity-lesson-{n}-browser-lab.html',
        } | ({'consoleNet8': True} if n == 17 else {})
        pack = json.loads(local(f'lesson-packs/{block}.json').read_text('utf8'))['lessons'][lesson_id]
        assert sum(a['taskPath'] == config['condition'] and a['projectPath'] == config['original'] for a in pack['projects']) == 1
        assert sha256(local(config['condition']).read_bytes()).hexdigest() == condition_sha
        original, source, lab = (local(config[k]) for k in ('original','source','lab'))
        assert sha256(original.read_bytes()).hexdigest() == original_sha
        assert sha256(source.read_bytes()).hexdigest() == source_sha
        html = lab.read_bytes()
        assert sha256(html).hexdigest() == lab_sha and len(html) < 8000
        check_text(lab.name, html)
        assert b"default-src 'none'" in html and b"connect-src 'none'" in html
        assert html.count(b'<script>') == html.count(b'</script>') == 1
        assert not re.search(br'<(?:iframe|form|object|embed)\b|<script\s|\b(?:src|href)\s*=', html, re.I)
        with ZipFile(original) as before, ZipFile(source) as added:
            prefix = 'solution/' if n == 17 else f'solution/Assets/MagistrOrbit/L{n}/'
            approved_members = ['README.md', 'solution/browser-lab.html', 'solution/КАК-ОТКРЫТЬ.md', *(prefix+s for s in scripts)]
            if n == 17:
                approved_members.append('solution/SeatPlan.csproj')
            approved_members += [prefix+'Art/'+name for name in SPRITES.get(n, {})]
            assert set(added.namelist()) == set(approved_members) and len(added.namelist()) == len(approved_members)
            assert all(0 < member.file_size < 8000 for member in added.infolist())
            assert before.namelist() == ['README.md'] and added.testzip() is None
            assert added.read('README.md') == before.read('README.md')
            assert added.read('solution/browser-lab.html') == html
            guide = added.read('solution/КАК-ОТКРЫТЬ.md')
            check_text('КАК-ОТКРЫТЬ.md', guide)
            if n == 17:
                assert 'Unity не нужна' in guide.decode('utf8')
                csproj = added.read('solution/SeatPlan.csproj')
                check_text('SeatPlan.csproj', csproj)
                root = ET.fromstring(csproj)
                assert root.attrib == {'Sdk':'Microsoft.NET.Sdk'}
                assert [e.tag for e in root] == ['PropertyGroup']
                assert {e.tag:e.text for e in root[0]} == {
                    'TargetFramework':'net8.0', 'OutputType':'Exe', 'TreatWarningsAsErrors':'true',
                }
            else:
                assert re.search(r'не (?:проверен|подтвержден)', guide.decode('utf8').lower())
            for sprite, size in SPRITES.get(n, {}).items():
                png = added.read(prefix+'Art/'+sprite)
                assert png.startswith(b'\x89PNG\r\n\x1a\n') and png[12:16] == b'IHDR'
                assert unpack('>II', png[16:24]) == size and png[24:26] == b'\x08\x06'
            for script in scripts:
                data = added.read(prefix+script)
                check_text(script, data)
                if n == 17:
                    assert (b'namespace Magistr.UnityL17' if script == 'SeatPlan.cs' else b'public static int Main') in data
                else:
                    assert f'namespace Magistr.{"Orbit.L" if n<=16 else "UnityL"}{n}'.encode() in data
        archives.add(source)
        labs.add(lab)
    return archives, labs
