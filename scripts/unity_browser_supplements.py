"""Validate checked offline Unity exercises and preserve the original project files."""
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

APPROVED = {'unity-development-drive-1-Q0SZr8OXSs4lJy2RlBmERjkK_gBsMFh': (['1f73c86d876a425572d2a53683d877fcff5e28eb8b7b7c81af9b83a440c433b6', '2dffe6b450b40e3f6f7d52d09387f59f34325146ac3a4df65ce1dae5c7528b67', '6fe7130ba7600a3fc6a4a22af499fa5b49fefc69d6372316a7aabdc01785f986', '4fb8fdcde37a8891d9ac6debd62b4f2b0b49386f42095154e34fd3bd2ee89f6e', '1948e001e8a6a9e72539e4ab9ad1ed23c6ff77e1aea21b0399457983be6e9bf7'], '5feacc9be74cf894e46a84172a2b7d3a14edd658146a758170e038244789adbf', ['README.md', 'solution/browser-lab.html', 'solution/КАК-ОТКРЫТЬ.md', 'solution/RaceTimes.cs']), 'unity-development-drive-12QRT1mQkvkLbfC9pKGu5kcX0XKsWuF69': (['74c5f9459652175a57b8027e07538b63e695a90d1e31586754ee2330ca1c1d7c', 'ba20800ac3ba78b7f5a1511c7d5e1c985f9cb42eec65c50f519cf85b2b8d0bc8', '069c828ebef3dac3a8bf0f6381ab14cf724cd716031863f1b7735a915a0088cc', 'b49f72a21b5c92143bd6ccb264da41c67a280294c43565f4f5312cfba4dafa1c', 'beec8fd2b76e29c830670f1be5e6db98321a9afea36e3509f83fa288ea1bbf32'], '83b3a822845260eabd70eb05440039f774980890d4ac3dda3b77b50a37598cb5', ['README.md', 'solution/browser-lab.html', 'solution/КАК-ОТКРЫТЬ.md', 'solution/Battery.cs']), 'unity-development-drive-1u0uZ4HsJ9stJfOKkhEjjrgFOsYX-yRk2': (['ae6580539e328b05218e4b5ae3755bdc680ee804c1f94fd292744263a84f38e0', '5c6a32f5fdd0523af05b23f54f91f90f541e33b12d164bab62b4b5eb5dc5d38e', 'c4e2cae15111a6538b74332b9001892c39c3bef0412a57493f75b17023e0f4ad', '6357a824752ffd724260f1fcc6380106c9c4a4bc443add08a88f521c50e12319'], 'a157820cd1dd077099d75633ee2b12bda702346c115c67196f974f5b0ee0e312', ['README.md', 'solution/browser-lab.html', 'solution/КАК-ОТКРЫТЬ.md']), 'unity-development-drive-1RbUa2ksHQHD3Q0TDL2IGfnjF4N8I6W1l': (['5d90b1197eb005c3b5e705ffdee229c2486cf884556816712dee280ea493bd60', 'dd7638824d2f2201089abf3dbafefa737c5500a8d4fed268ed7305b47d7ea23a', '8a8c08a16cf2f1024dc2e85e0d185da761df4295cd2a8aca4a4f406a09370b4c', '39cc33c06a5c807ce95a5e36f94d2e7199d6ea9335c65521ea921c356c4c7893'], 'a53139ccc6f0f1170ab730bc906ff6e452e33cf599eedc5fe591f3a540148904', ['README.md', 'solution/browser-lab.html', 'solution/КАК-ОТКРЫТЬ.md'])}

def validate_unity_browser_supplements(local, check_text, lessons):
    records = json.loads(Path('src/unity-browser-supplements.json').read_text('utf8'))
    assert set(records) == set(APPROVED)
    archives, assets = set(), set()
    for key, c in records.items():
        expected, readme_sha, members = APPROVED[key]
        lesson = lessons[key]
        assert lesson['courseId'] == 'unity-development'
        n = int(lesson['displayNumber'])
        prefix = f'lesson-packs/unity-{(n-1)//5+1:02d}/{n}/'
        pack = json.loads(local(prefix.rsplit('/',2)[0]+'.json').read_text('utf8'))['lessons']
        names = [c[k] for k in ('condition','original','source','lab')] + ([c['editable']] if n in (29,30) else [])
        assert names[:4] == [prefix+'project.md',prefix+'project-solutions.zip',prefix+f'unity-lesson-{n}-editable-source.zip',prefix+f'unity-lesson-{n}-browser-lab.html']
        assert set(c) == {'condition','original','source','lab','kind'} | ({'editable'} if n in (29,30) else set())
        assert c['kind'] == ('browser-csharp' if n in (29,30) else 'original-browser')
        assert sum(p['projectPath'] == c['original'] and p['taskPath'] == c['condition'] for p in pack[key]['projects']) == 1
        paths = [local(name) for name in names]
        assert [sha256(p.read_bytes()).hexdigest() for p in paths] == expected
        _, original, source, lab, *code = paths
        check_text(lab.name, lab.read_bytes())
        assert b"default-src 'none'" in lab.read_bytes() and b"connect-src 'none'" in lab.read_bytes()
        with ZipFile(original) as before, ZipFile(source) as added:
            assert before.namelist() == ['README.md'] and added.testzip() is None
            assert added.namelist() == members
            readme = before.read('README.md')
            assert sha256(readme).hexdigest() == readme_sha and added.read('README.md') == readme
            (html_member,) = [m for m in members if m.endswith('.html')]
            assert added.read(html_member) == lab.read_bytes()
            for f in code:
                check_text(f.name, f.read_bytes())
                assert added.read('solution/'+f.name) == f.read_bytes()
        archives.add(source)
        assets.update({lab, *code})
    return archives, assets
