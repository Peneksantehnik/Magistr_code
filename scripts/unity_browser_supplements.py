"""Validate checked offline Unity exercises and preserve the original project files."""
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

APPROVED = {'unity-development-drive-1-Q0SZr8OXSs4lJy2RlBmERjkK_gBsMFh': (['1f73c86d876a425572d2a53683d877fcff5e28eb8b7b7c81af9b83a440c433b6', '2dffe6b450b40e3f6f7d52d09387f59f34325146ac3a4df65ce1dae5c7528b67', '6fe7130ba7600a3fc6a4a22af499fa5b49fefc69d6372316a7aabdc01785f986', '4fb8fdcde37a8891d9ac6debd62b4f2b0b49386f42095154e34fd3bd2ee89f6e', '1948e001e8a6a9e72539e4ab9ad1ed23c6ff77e1aea21b0399457983be6e9bf7'], '5feacc9be74cf894e46a84172a2b7d3a14edd658146a758170e038244789adbf', ['README.md', 'solution/browser-lab.html', 'solution/КАК-ОТКРЫТЬ.md', 'solution/RaceTimes.cs']), 'unity-development-drive-12QRT1mQkvkLbfC9pKGu5kcX0XKsWuF69': (['74c5f9459652175a57b8027e07538b63e695a90d1e31586754ee2330ca1c1d7c', 'ba20800ac3ba78b7f5a1511c7d5e1c985f9cb42eec65c50f519cf85b2b8d0bc8', '069c828ebef3dac3a8bf0f6381ab14cf724cd716031863f1b7735a915a0088cc', 'b49f72a21b5c92143bd6ccb264da41c67a280294c43565f4f5312cfba4dafa1c', 'beec8fd2b76e29c830670f1be5e6db98321a9afea36e3509f83fa288ea1bbf32'], '83b3a822845260eabd70eb05440039f774980890d4ac3dda3b77b50a37598cb5', ['README.md', 'solution/browser-lab.html', 'solution/КАК-ОТКРЫТЬ.md', 'solution/Battery.cs']), 'unity-development-drive-1u0uZ4HsJ9stJfOKkhEjjrgFOsYX-yRk2': (['ae6580539e328b05218e4b5ae3755bdc680ee804c1f94fd292744263a84f38e0', '5c6a32f5fdd0523af05b23f54f91f90f541e33b12d164bab62b4b5eb5dc5d38e', 'c4e2cae15111a6538b74332b9001892c39c3bef0412a57493f75b17023e0f4ad', '6357a824752ffd724260f1fcc6380106c9c4a4bc443add08a88f521c50e12319'], 'a157820cd1dd077099d75633ee2b12bda702346c115c67196f974f5b0ee0e312', ['README.md', 'solution/browser-lab.html', 'solution/КАК-ОТКРЫТЬ.md']), 'unity-development-drive-1RbUa2ksHQHD3Q0TDL2IGfnjF4N8I6W1l': (['5d90b1197eb005c3b5e705ffdee229c2486cf884556816712dee280ea493bd60', 'dd7638824d2f2201089abf3dbafefa737c5500a8d4fed268ed7305b47d7ea23a', '8a8c08a16cf2f1024dc2e85e0d185da761df4295cd2a8aca4a4f406a09370b4c', '39cc33c06a5c807ce95a5e36f94d2e7199d6ea9335c65521ea921c356c4c7893'], 'a53139ccc6f0f1170ab730bc906ff6e452e33cf599eedc5fe591f3a540148904', ['README.md', 'solution/browser-lab.html', 'solution/КАК-ОТКРЫТЬ.md'])}

APPROVED.update({'unity-development-drive-1OItTgJ-KZPiLB8ETfTze7oPQuCFzW-qP': (['6ecebda1b9b2e1fddb0a93afa0d27a457dceabf0bbd0716e722f4b4be3db3efb', 'd7c8f7717974703a55af100b6288ba7b8243bbbbf2031db6dd835ac9d35f0db1', 'd17d1da69ae09b7c873438785fdf377b43f0cca5d4c0f98513018926e75e4afa', 'af617f3ae302ff5e4cd5fdb113c8bbf86ded048dcaca488743e23ab7ba0f7ec8'], 'ebd237abc0847b169b262d70df12a312a4e45eb4683f5dea3e5775447c9cdc28', ['README.md', 'solution/browser-lab.html', 'solution/КАК-ОТКРЫТЬ.md']), 'unity-development-drive-1PYXrTtoiWL1oTdw5a0OKOqm-bAyTXZTD': (['e4a5e78df5847d1085a88a404789deb4ca7898edf91477b6d4463f6e5ee5314f', 'be2f8cf61dbc4f2e51ee1e381855b9c3ad20ffe6d7c77da4bf1634bf381fd7fd', 'd4fc39fbbd70437a4cc938a3c2babae9f285fef2c93d9cfdabca60892ed22987', 'e64a930436229e6f8d5e47456fec02a992fc08b60c94a7c5cb6db73f95e6db15'], '6170e3dd0858a80e7054fe7fdda244c93b51cb164929393d2a996f2784339e55', ['README.md', 'solution/browser-lab.html', 'solution/КАК-ОТКРЫТЬ.md']), 'unity-development-drive-1jIV7pNYwKdaogK3P8xDcVPE2Ei6B9-YU': (['7c2a36f8df0fccea75d9b5daf8983a1c9e6e336af1300b63f20508b45d10aff3', 'd5bb30915ef75acfb74a722bd969c5c2c5967066baef763b038e3a6a5b9964fa', 'dae51072f1e2a1901aea50b5be4c7dfd0b4d1416e36b3b6b9652ed8bcf725512', '7764d217079895b472dedaf9e65fdee05328ae0e3c20389db1082f6537c53dfc', '9b14da7dad237af812058b9a3b73bedf29ecc15bad54744e7f012bcaae9c3957'], '0148fcd9e7df3476ba965bac9fc1b74c5901176b97fb43145ae6ea880d7a9456', ['README.md', 'solution/browser-lab.html', 'solution/КАК-ОТКРЫТЬ.md', 'solution/LaneMath.cs']), 'unity-development-drive-1v2tr74JwXVSiHvYWcuPSSyGuoQhyyhyj': (['28a5c7ce0bab63e0acde93ad120b126b408ab87d1ed5101a40f8891fe99f3f8d', 'd305c88359c152de07ecd3a0c670e99cd26dac6881e5fae1ac7cb70b142e86ac', 'ae1a4d9cd6d52aed52534de576e2de02391b6ca63e2fb9924b1838b46dc70086', '4bca228d4928d2028a964ed9bc6761aab20cf22ff2e9eb24f6804882120b1bf7', '29574318ee752c1ce4fc370318f3c728763bc42ed1959366dbbbeaafece36e2a'], 'c8618e48254a9306444d221ef5b6f527376e5a50e9630a594c9fbf5708b88962', ['README.md', 'solution/browser-lab.html', 'solution/КАК-ОТКРЫТЬ.md', 'solution/SectionMath.cs'])})

APPROVED.update({'unity-development-drive-18F6N20sZFUPr6oexmJQ5vQU-8nQjKpbb': (['07e32f9a6b187c4c2272a1bea27a087699442fddac71a92ed6185e1b6013018e', '94d07f6179f8df9b98590ec2dc70de6aec928dec0e11779aff31463b86eb4227', 'b4094d717efee1dc42264077ecb7789691020e36646a334fa4d2dbdeb0000e11', '50148d1f4c44082e080d38436ba1d472289ae653bf3d2ca0b514b67c1c2aa466'], '81b716cd58b370f6074796b022df89d3b334eb251f37412b858e94e179683720', ['README.md', 'solution/browser-lab.html', 'solution/КАК-ОТКРЫТЬ.md']), 'unity-development-drive-1qVUV8Pl4WvjGNN3qdxDOyfpl7BFS2Li9': (['01c00140eadb8550ef44859c21db19e108803956b8ec1255b014e20b0f4b7a3c', '8b9066a10ec810a06c62402afea011f4dcd472c51350cbf6b50e94fc0167a49a', 'c91db38e323c46c515df6c6cef1b6bfa38708b01ce5fbf25c35e3f40af9e5b6b', '01917b4c37024e4615183657a4b016ab7bfe54c6fe0f8e1e79d1b16413a5ad34'], 'c4e3a3e0ee1f67ad648d377c5652536d9d381c2cf7c5f92cf555c1f31275677b', ['README.md', 'solution/browser-lab.html', 'solution/КАК-ОТКРЫТЬ.md', 'solution/checklist.csv']), 'unity-development-drive-1imTIVbeop-4-5kl01I_Yh_rKvklVzG4v': (['585f6d2258ba8abe852e43167aa699696b5b24b86e0fc2242ebbac2e9b811452', '5225226f8e7314757a30408ca93c56e95cb6532c94223d3dae624cddacd24825', '885d42a5918081c2ce0cbbd221f42ec33af4783bad109eacff36d4400c863b46', 'ba8977bd42d6da2c2b3128551a4a842331699c9bff25ae51c8bdfc3ac69b9d7d', 'b48eef63e75bcfeab80b0e6cca6f29dab960a930d63e26e620a3d3accda6037a'], '2e05c565ec0c96ed35a5eb29f63d5aa980fc2f94d0b209f04c61b0e004b192d9', ['README.md', 'solution/browser-lab.html', 'solution/КАК-ОТКРЫТЬ.md', 'solution/RootMotionSample.cs']), 'unity-development-drive-1Pv5sBBaxW2P8S9pZVgI9HBYaV8uymvHj': (['f9ad8a7579b8b7cbf7558d9a5d7539fd87d872de559512fa5010804a032ecd93', '572493776f386be7cce9a01ccbf5b3b32e8697f254bd3181ce7d2c9c3cd6f1bf', '229365618ce4d1a5af98d84596bf3eb8d356cf26a202840c998b51473ab412ac', '3d9b1c1e7fab91abfe73e4522230bbddb8a6a7637a33c9db2b886eca89265377'], 'aef1c553acf4adc9793624d73dc6ff0903f023853b0f856415edd275ab1c8e82', ['README.md', 'solution/browser-lab.html', 'solution/КАК-ОТКРЫТЬ.md', 'solution/checklist.csv'])})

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
        names = [c[k] for k in ('condition','original','source','lab')] + ([c['editable']] if 'editable' in c else [])
        assert names[:4] == [prefix+'project.md',prefix+'project-solutions.zip',prefix+f'unity-lesson-{n}-editable-source.zip',prefix+f'unity-lesson-{n}-browser-lab.html']
        assert set(c) == {'condition','original','source','lab','kind'} | ({'editable'} if 'editable' in c else set())
        assert c['kind'] == ('browser-csharp' if 'editable' in c else 'original-browser')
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
