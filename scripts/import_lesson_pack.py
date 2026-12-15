"""Convert the approved first-block ZIP into lesson cards and original downloads."""
from io import BytesIO
from pathlib import Path, PurePosixPath
import hashlib
import json
import re
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

SOURCES = {
    '01. Знакомство с Python': '1',
    '01.2. Слепая печать': '1-2',
    '02. Переменные': '2',
    '03. Работа с целыми числами': '3',
    '04. Самостоятельная практика и отладка': '4',
}

def md_parts(source):
    current = None
    fence = None
    records = []
    for line in source.splitlines(keepends=True):
        marker = re.match(r'^ {0,3}(`{3,}|~{3,})(.*)$', line.rstrip('\r\n'))
        if marker:
            seq, tail = marker.groups()
            if fence is None:
                fence = seq
            elif seq[0] == fence[0] and len(seq) >= len(fence) and not tail.strip():
                fence = None
        match = re.fullmatch(r'## (\d{2}\. .+?)\s*',line) if fence is None else None
        if match:
            current = {'title':match.group(1), 'body':''}
            records.append(current)
        elif current is not None:
            current['body'] += line
    assert fence is None, 'Unclosed code fence'
    for item in records:
        item['body'] = item['body'].strip()
        assert item['title'] and item['body']
    assert [int(item['title'].split('.')[0]) for item in records] == list(range(1,len(records)+1))
    return records

def get_text(blob):
    return blob.decode('utf-8-sig')

def strip_title(md):
    title, _, rest = md.partition('\n')
    assert title.startswith('# ') and rest.strip()
    return title.removeprefix('# ').strip(), rest.strip()

def make_zip(entries):
    buf = BytesIO()
    with ZipFile(buf,'w',compression=ZIP_DEFLATED) as z:
        for name, blob in entries.items():
            item=ZipInfo(name)
            item.compress_type=ZIP_DEFLATED
            z.writestr(item,blob)
    return buf.getvalue()

def import_pack(source):
    p=Path('public-content')
    pack_dir=p/'lesson-packs'
    assert not pack_dir.exists(), 'Refusing to overwrite an existing pack directory'
    pack_dir.mkdir()
    lessons={}
    def write(dest, content):
        path=pack_dir/dest
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(content)
        return path.relative_to(p).as_posix()
    with ZipFile(source) as z:
        names=z.namelist()
        assert len(names)==len(set(names)) and z.testzip() is None
        assert all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and '\\' not in n for n in names)
        for folder,key in SOURCES.items():
            lesson_id=f'python-lesson-{key}'
            result={}
            for group,title,sol_prefix in (
                ('tasks','Практические задания','практических'),
                ('extra','Дополнительные задания','дополнительных'),
            ):
                part=z.read(f'{folder}/{title}.md')
                exercises=md_parts(get_text(part))
                entry={'taskTitle':title,'taskPath':write(f'block-01/{key}/{group}.md',part),'exercises':exercises}
                sol=f'{folder}/Решения {sol_prefix} заданий.zip'
                if sol in names:
                    raw=z.read(sol)
                    with ZipFile(BytesIO(raw)) as solution:
                        assert solution.testzip() is None
                        expected={f'{i:02d}.py' for i in range(1,len(exercises)+1)}
                        assert len(solution.namelist())==len(expected) and set(solution.namelist())==expected
                    entry['solutionPath']=write(f'block-01/{key}/{group}-solutions.zip',raw)
                result[group]=entry
            projects=[]
            for n in names:
                if not n.startswith(f'{folder}/Проекты/') or not n.endswith('/Задание.md'): continue
                raw=z.read(n)
                title,body=strip_title(get_text(raw))
                program=z.read(n.removesuffix('Задание.md')+'solution.py')
                prefix=f'block-01/{key}/project-{len(projects)+1}'
                instructions=('# Как запустить\n\n1. Распакуйте архив.\n2. Откройте «Задание.md».\n'
                              '3. В терминале этой папки выполните `python solution.py`.\n'
                              '   На Windows, если команда не найдена, попробуйте `py solution.py`.\n')
                bundle=make_zip({'Задание.md':raw,'solution.py':program,'README.md':instructions.encode()})
                projects.append({'title':title,'body':body,'taskPath':write(prefix+'.md',raw),
                                 'projectPath':write(prefix+'.zip',bundle)})
            if projects: result['projects']=projects
            if f'{folder}/Самопроверка.md' in names:
                raw=z.read(f'{folder}/Самопроверка.md')
                title,body=strip_title(get_text(raw))
                result['check']={'title':title,'body':body,'path':write(f'block-01/{key}/self-check.md',raw)}
            lessons[lesson_id]=result
    block={'lessons':lessons}
    (pack_dir/'block-01.json').write_text(json.dumps(block,ensure_ascii=False,indent=2)+'\n','utf-8')
    print('SHA-256 source:',hashlib.sha256(source.read_bytes()).hexdigest())
    print('Imported',len(lessons),'lessons,',sum(len(l[g]['exercises']) for l in lessons.values() for g in ('tasks','extra')),'exercises')

if __name__=='__main__':
    import_pack(Path(sys.argv[1]))
