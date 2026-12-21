"""Only lessons 13–16: alternative C# sources and offline model beside immutable original."""
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

APPROVED = {
    'unity-development-drive-19Ziosa0KUJQ1GK1jze2omLLmC4LrvNov': [13, 'b919b80e3cfe02b97facab3c98ed128a4d478ed794244669e6666e5fd129c310', '6065ea566b726fbf50596e442f90780f2e403f70e0f00d9ecf87cd8522c1f89e', '68a9daa5dc35f7fe1ca7f443a691ea8c3923bf88454776cb4ce3bf4a49dea814', '23ced1a5ebb5fe5a853e3bcb258105513ea4ea77efcbc119305feb8d64bb81bd', ['OrbitHudBehaviour.cs', 'OrbitHudRules.cs', 'OrbitScoreToken.cs']],
    'unity-development-drive-1oRUgzsyBXoTjZO5jcxRnfCkWGHAY61aD': [14, 'c6c41d1238633fd2ba897343f266eb0f700c2d8c75aa6077052e59d86b2f513f', '60abe193d2d19bc0524741e058278d0deac4b4afce22eec9c06e3bd36c05d4bf', 'c7849b9b0b3588d7c30bb5565f798f5c18a9554b49736a746156447394581fff', 'ed94300e35d3dff57ff710c6ebcd0e0a5b931dc8f89f522bbf4420842f3e8f3b', ['OrbitTrackMark.cs', 'OrbitTrackRules.cs', 'OrbitTrackSpawner.cs', 'OrbitTrackTrail.cs']],
    'unity-development-drive-1FsVlJn8uXRPmTMktGGjyaxPmpHjV0KTG': [15, 'e87da1b1f44e812c09992a830978dcb420988bdd8a8159988ebaa7c0c52c6c8c', '978e38c783d1fdbc618b85fce7b166f373b8aeb67f61751393f01a5facbf2248', 'e0e972f98dbc59ffe2ab90b7cf292e870ab8ff30f095545d71ebdf87bd3df00a', '9f9d54d7b76bd1ab3fd6c87de4ee0b13c901ec104a8e8e8a0c897e8d1bdebc6a', ['OrbitSceneFlow.cs', 'OrbitSceneRules.cs']],
    'unity-development-drive-1a7RM04PRYQWDJ-j8Vzx-m_vSpumyk9gF': [16, '6ca3450b6d24a78b64f0923530aa1ff8ac55d1f15b0fdc0b40080d16ecf19940', 'eb72b04d206abe9663c553394aa28e8576a5e336323223570fe3a45a91ad6eaa', '43449b58f96b28512fa5db82ab9de6f842775574f735c46a2af82fec05324912', 'e4bf8198cc9d5d826cf768f52c637697a01cbe368b93034c08822b7bca5d3b5b', ['OrbitModulePickup.cs', 'OrbitModuleRules.cs', 'OrbitModuleSpawner.cs', 'OrbitModulesBehaviour.cs']],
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
        }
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
            prefix = f'solution/Assets/MagistrOrbit/L{n}/'
            approved_members = ['README.md', 'solution/browser-lab.html', 'solution/КАК-ОТКРЫТЬ.md', *(prefix+s for s in scripts)]
            assert set(added.namelist()) == set(approved_members) and len(added.namelist()) == len(approved_members)
            assert all(0 < member.file_size < 8000 for member in added.infolist())
            assert before.namelist() == ['README.md'] and added.testzip() is None
            assert added.read('README.md') == before.read('README.md')
            assert added.read('solution/browser-lab.html') == html
            guide = added.read('solution/КАК-ОТКРЫТЬ.md')
            check_text('КАК-ОТКРЫТЬ.md', guide)
            assert re.search(r'не (?:проверен|подтвержден)', guide.decode('utf8').lower())
            for script in scripts:
                data = added.read(prefix+script)
                check_text(script, data)
                assert f'namespace Magistr.Orbit.L{n}'.encode() in data
        archives.add(source)
        labs.add(lab)
    return archives, labs
