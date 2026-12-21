"""Validate four standalone browser supplements without replacing the original condition."""
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

APPROVED = {'unity-development-drive-1uutEKME80c7NH7Gbtzd4o4LK2wpzC-kp': ['unity-05/25', 'c7adda5b06585612d03ced19483a84a283e15bd154e5a362dbfe85eb70485199', 'b547be10249d0386d3119d7893ab8c83ad328b22c2f2ad3c4074b3ad9ee6998d', '83ddbf4bc00e145a884c2c69f0c9641cd2c91cee3d5a18f0042dabba0a06c693', '0ae2fab05928387a4b1b3740d8f164882da42050f677abdd9919f9be3a786a50', '3215aaa249d3e0dc37c48a8a1e9ffa0e50903b4676aba7e767eb90c979147d7b', 'eef65566d94f87eafd903a30c337f624e41b1e1b9c71c33d33aba8906859c47f', ['solution/Assets/MagistrOrbit/L25/PreviewClock.cs', 'solution/browser-lab.html', 'solution/КАК-ОТКРЫТЬ.md']], 'unity-development-drive-19VVAQ5EVxZI3dy2tipW7AAwmk-_ZcmpR': ['unity-06/26', '0d6655caab8a56fa8615a7d21b29b95cff366615d2f69ce7b89ee0f1eee3a077', '5e831c70444258292c9d870194b2c0c6d2f7dd598bfcd7e0c75f5740ae5bc036', 'f48bd25d5fd276b7ad65b41f19463043f00ea128b5a1a18ddcd93d264e4d2a57', '2611dfaa39e45bfc9acdb92f6d7995e3758f7d6102c5f32d1364ad47b3447f7b', 'be7faaaef03110766ddd3073e727814a5c89f99ed1d2824b2a4dbebb2805d3d0', '004fc6ed65402ac76644a02d86432697d01bc049661e04d25503f4eb9957aa08', ['solution/Assets/MagistrOrbit/L26/ParallaxFrame.cs', 'solution/Assets/MagistrOrbit/L26/SceneryFollow.cs', 'solution/browser-lab.html', 'solution/canyon-strip.svg', 'solution/КАК-ОТКРЫТЬ.md']], 'unity-development-drive-1ToV13zqLTMrSreu25xxKJL6vkSbYJOcO': ['unity-06/27', 'fc480cf6d4f5dafdd562c26356cb0aa4785ecb4e4d5e4f0459454978a2d06568', '159b6d0f86663fa5a207279c175d3ed605559e64138a3b0447dfebd52fa6846a', '1416b7c7a0ba154a076c8bd83b15ab732f46e1b4e44039181ec9939806b7254c', 'b1d4c397e957b0d4b2fda87f6161a4a14195c13882e0a872b5a29282a14d536b', '18d07f9ec0852eb1c1f180895f0b82184b0da366c9027d92589d674f677633ec', 'a47983f68dfb6488a78249d37e40a0956adf1ed411d6d5a6ce2692f78e479e79', ['solution/Assets/MagistrOrbit/L27/RegressionSamples.cs', 'solution/browser-lab.html', 'solution/editable-checklist.csv', 'solution/КАК-ОТКРЫТЬ.md']], 'unity-development-drive-1YdSVtR3ZW3DiytLUN5eso9-n_umIZ_l0': ['unity-06/28', '3d0c586ef4cf8ba85e86d5bab5022fd85b2f64e4e2d9d84886f75501794b9d82', 'd7df0d7098020e914e69a3f7857c07e96b9ecf2bf5cea9cbe05766758399e503', 'f04f8f6f469dcb03178a2b26632c643752043daedbdf32193b7d986175004af3', '77d63119d0081c1a794ef9c145c7dafde0b16aedbe48f24851fccdce6b54b2a3', '9bb8f27a98755a26e446e7157da41411d1eb895824b12e859a2160466f11a347', 'a286698dd173a9816cc3a766c86ed1d5cf5882158065d6ad83b328227e793567', ['solution/01-start.png', 'solution/02-change.png', 'solution/03-finish.png', 'solution/browser-lab.html', 'solution/demo-plan.md', 'solution/КАК-ОТКРЫТЬ.md']]}

def digest(data):
    return sha256(data).hexdigest()

def validate_unity_rehearsal_supplements(local, check_text, lessons):
    records = json.loads(Path('src/unity-rehearsal-supplements.json').read_text('utf8'))
    assert set(records) == set(APPROVED)
    archives, assets = set(), set()
    for key, c in records.items():
        folder, old_zip, old_md, old_readme, zip_sha, html_sha, editable_sha, members = APPROVED[key]
        prefix = 'lesson-packs/' + folder + '/'
        n = int(folder.rsplit('/',1)[1])
        approved = dict(condition=prefix+'project.md', original=prefix+'project-solutions.zip',
            source=prefix+f'unity-lesson-{n}-editable-source.zip',
            lab=prefix+f'unity-lesson-{n}-browser-lab.html',
            editable=prefix+{25:'PreviewClock.cs',26:'ParallaxFrame.cs',27:'RegressionSamples.cs',28:'demo-plan.md'}[n],
            kind={25:'timers',26:'parallax',27:'regression',28:'rehearsal'}[n])
        assert c == approved
        assert lessons[key]['courseId'] == 'unity-development'
        pack = json.loads(local('lesson-packs/'+folder.split('/')[0]+'.json').read_text('utf8'))['lessons']
        assert sum(p['projectPath'] == c['original'] and p['taskPath'] == c['condition'] for p in pack[key]['projects']) == 1
        condition, original, source, lab, editable = (local(c[k]) for k in ('condition','original','source','lab','editable'))
        assert [digest(p.read_bytes()) for p in (condition, original, source, lab, editable)] == [old_md,old_zip,zip_sha,html_sha,editable_sha]
        html=lab.read_bytes()
        check_text(lab.name, html)
        assert b"default-src 'none'" in html and b"connect-src 'none'" in html
        check_text(editable.name, editable.read_bytes())
        with ZipFile(original) as before, ZipFile(source) as added:
            assert before.namelist() == ['README.md'] and added.testzip() is None
            expected = {'README.md',*members}
            assert len(added.namelist()) == len(expected) and set(added.namelist()) == expected
            assert digest(before.read('README.md')) == old_readme
            assert added.read('README.md') == before.read('README.md')
            assert added.read('solution/browser-lab.html') == html
            (m,) = [p for p in members if p.endswith('/'+editable.name)]
            assert added.read(m) == editable.read_bytes()
        archives.add(source)
        assets.update({lab, editable})
    return archives, assets
