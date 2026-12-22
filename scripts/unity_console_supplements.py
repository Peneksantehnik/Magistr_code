"""Preserve original console examples, add checked standalone .NET project and local model."""
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
APPROVED = \
{'unity-development-drive-15vnSb7LDYEWjqJK7HCgqKS47IT0ez_vW': [55,
                                                               ['82ebc29c341c4aa5e2378ff35a0192878c863c09bcf924d9a67ffdc8ba85e35d',
                                                                'c178b6ffc9d8c8717657661c42965052ddff0a75ee27e512e92f025426269b8e',
                                                                '5c0ad44bdac17764c97bfdb8abe1c37a4794bb87701e556af624b9b1d4f76fc3',
                                                                '11ffd0f24e549128ed2a3600ecb2a24eee11d8b1693fb368d3a59c863a57b487',
                                                                'f3319b2210d8f069c91db69c58c32a4a70d1eedbf016c8d7a3928bcce4bf819e'],
                                                               'bd527bfe3b3148324c6a1d12e401a0839b51fb657d8c18c85d0324bf64698b86',
                                                               'EnergyCell.cs',
                                                               '84bc626c0c092d8e21ed3a316c1f4f46f7e401b8eb8621777e5f275908f0d7a5'],
 'unity-development-drive-1EFE_Nhoe0QqvmB9l2GvRnuqgZ2nPt4m9': [53,
                                                               ['124332387cd0f04ba89195f47566810594ff1bbf1c749d097f02645d74d544a9',
                                                                '350de2cdbbbe6787b310ebc946575ba88775f9863ed0fa3c71ee8dcee4b8b1d4',
                                                                '0d94112c0709f146a0032b9499822b45695e4e9cd15bdbaa935974329ef0975a',
                                                                'f5e91c3694a955470185bd824b6e820b4488d0d6427df14afe56edbfa729d944',
                                                                '809317a58516d5528687f518b201073cda6a6ec753297a8605d29059178dcf71'],
                                                               '5b29218043b9b205b8da415888adc13808a4b108d4c7379a1a6fe8518ed5e155',
                                                               'Exhibit.cs',
                                                               '84bc626c0c092d8e21ed3a316c1f4f46f7e401b8eb8621777e5f275908f0d7a5'],
 'unity-development-drive-1JRb1SpFhDyGmmYmjTM5KN8Q9rMNzbQzi': [54,
                                                               ['f6573030a0134e82eab61ee86184c29cdb402e9d75345878e463e9cb027062af',
                                                                '65b1293c789da75becb873bdc721a66c3cda47cee92c75b38cc5b75b9643da29',
                                                                '258bc00ff0b43a8a288320a196a5b46030efd0c1358fa53f5639637ada3ba545',
                                                                '7e012fe40c0f86bfe4ae6dee90b635265e8cde737c11e3022be0d0a0e463e8c7',
                                                                '458c99376f02cf2da748623cbbf59f43cd8a9debc9168e832f8c559b7bf1eed0'],
                                                               '0d2a3728acb0084ebf609de8b9ef038401cfb2d1262cc44df18b81f9ca6678f6',
                                                               'Display.cs',
                                                               '84bc626c0c092d8e21ed3a316c1f4f46f7e401b8eb8621777e5f275908f0d7a5'],
 'unity-development-drive-1XfkbDhGuTf-Np2MuXTaemmRVPanR-g0m': [52,
                                                               ['66526dc801f116867ba4744f2ce6ef898319cb6809634849fe2afe3a6a9feba5',
                                                                '8a01b7571a29dd4689f8380cd9c654440b04d78b104d3b8023d3df2307f50857',
                                                                '8cba6e1fa2333a1423c4247dd6f964e942d2ef54e8ba36ec879623f0ec82694f',
                                                                '547640c81ed8bc7b5991e96c0f4bb0d4d3979b4bbad64e71b2518c45c4bc2869',
                                                                'd8ab2f65e629a65c3c659e08c805dd0856cbfa04012647ae9ebb9fefb7368818'],
                                                               '06b07e2eaf3f167f7de669a9eebd80b5256324e6379676c8c66c6cf9a2f027aa',
                                                               'Pass.cs',
                                                               '84bc626c0c092d8e21ed3a316c1f4f46f7e401b8eb8621777e5f275908f0d7a5']}

def validate_unity_console_supplements(local, check_text, lessons):
    records=json.loads(Path('src/unity-console-supplements.json').read_text('utf8'))
    assert set(records)==set(APPROVED)
    archives,assets=set(),set()
    for key,c in records.items():
        n,expected,readme_hash,cs_name,project_hash=APPROVED[key]
        lesson=lessons[key]
        assert lesson['courseId']=='unity-development'
        prefix=f'lesson-packs/unity-11/{n}/'
        assert set(c)=={'condition','original','source','lab','editable','kind'} and c['kind']=='console-oop'
        paths=[local(c[k]) for k in ('condition','original','source','lab','editable')]
        assert [c[k] for k in ('condition','original','source','lab','editable')]==[
            prefix+'project.md',prefix+'project-solutions.zip',prefix+f'unity-lesson-{n}-console.zip',prefix+f'unity-lesson-{n}-oop-lab.html',prefix+cs_name]
        assert [sha256(p.read_bytes()).hexdigest() for p in paths]==expected
        pack=json.loads(local('lesson-packs/unity-11.json').read_text('utf8'))['lessons'][key]
        assert sum(p['projectPath']==c['original'] and p['taskPath']==c['condition'] for p in pack['projects'])==1
        _,old,source,lab,code=paths
        for f in (lab,code):check_text(f.name,f.read_bytes())
        assert b"default-src 'none'" in lab.read_bytes() and b"connect-src 'none'" in lab.read_bytes()
        with ZipFile(old) as before,ZipFile(source) as added:
            assert before.namelist()==['README.md','solution/'+cs_name]
            assert before.testzip() is None and added.testzip() is None
            assert added.namelist()==['README.md','solution/'+cs_name,'solution/Practice.csproj','solution/browser-lab.html','solution/КАК-ОТКРЫТЬ.md']
            for name in before.namelist():assert before.read(name)==added.read(name)
            assert sha256(added.read('README.md')).hexdigest()==readme_hash
            assert added.read('solution/'+cs_name)==code.read_bytes()
            assert added.read('solution/browser-lab.html')==lab.read_bytes()
            project=added.read('solution/Practice.csproj')
            assert sha256(project).hexdigest()==project_hash
            root=ET.fromstring(project);assert root.get('Sdk')=='Microsoft.NET.Sdk'
            assert root.findtext('PropertyGroup/TargetFramework')=='net8.0' and root.findtext('PropertyGroup/OutputType')=='Exe'
            assert b'PackageReference' not in project and b'UnityEngine' not in code.read_bytes()
        archives.add(source);assets.update({lab,code})
    return archives,assets
