"""Package and validate the authored web practice blocks; never executes student code."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

BLOCKS = {f'web-{group:02}': list(range(5*group-4,5*group+1)) for group in range(2,8)}
BLOCKS['web-08'] = [36,37,38,74,40]
EXTENSIONS = {'.html':'html', '.css':'css', '.js':'javascript', '.json':'json',
              '.svg':'xml', '.md':'markdown', '.txt':'text', '.sh':'bash'}


def solution_view(files):
    if set(files) == {'solution.md'}:
        return files['solution.md'].strip() + '\n'
    blocks = []
    for name,value in files.items():
        marker = '`'*max(3, max((len(t) for t in re.findall(r'`+',value)),default=0)+1)
        lang = EXTENSIONS[PurePosixPath(name).suffix]
        text = f'{marker}{lang}\n{value.rstrip()}\n{marker}' if lang!='markdown' else value.rstrip()
        blocks.append(f'**Файл `{name}`**\n\n{text}')
    return '\n\n'.join(blocks)+'\n'


def sane_path(name):
    p = PurePosixPath(name)
    return (p.suffix in EXTENSIONS and len(p.parts)<=6 and p.parts
            and all(re.fullmatch(r'[\w-][\w .-]*',part) and not part.endswith(('.', ' ')) for part in p.parts)
            and p.as_posix()==name)


class ExampleHtml(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        assert tag not in {'base','embed','iframe','object'}, tag
        values = dict(attrs)
        assert not(tag=='meta' and values.get('http-equiv','').lower()=='refresh')
        for k,v in attrs:
            assert not k.startswith('on'), k
            if k=='id':
                assert v and v not in self.ids, v
                self.ids.add(v)
            if k in {'href','src','action','formaction','poster'} and v:
                assert not re.match(r'^([a-zA-Z][\w+.-]*:|/)',v.strip()), v
                self.refs.append(v)


def zip_entries(f, files):
    with ZipFile(f,'w') as archive:
        for name,value in files.items():
            entry=ZipInfo(name)
            entry.compress_type=ZIP_DEFLATED
            archive.writestr(entry,value.encode('utf-8'))


def worksheet(lesson,group):
    intro = f'# {lesson}\n\n{group["intro"]}\n\n## Практические задания\n\n'
    return intro+'\n\n'.join(f'### {x["title"]}\n\n{x["body"]}' for x in group['exercises'])+'\n'


def build(block,source,public):
    target=public/'lesson-packs'
    database=json.loads((public/'data/lessons.json').read_text('utf-8'))
    lessons={x['id']:x for x in database}
    data={}
    for n in BLOCKS[block]:
        lessonid=f'web-development-lesson-{n}'
        draft=json.loads((source/f'{n}.json').read_text('utf-8'))
        assert set(draft)=={'intro','exercises'} and draft['intro'].strip(),n
        stem=f'lesson-packs/{block}/{n}/'
        out=public/stem
        out.mkdir(parents=True,exist_ok=True)
        group=dict(taskTitle='Практические задания',taskPath=stem+'tasks.md',
                   solutionPath=stem+'tasks-solutions.zip',intro=draft['intro'].strip(),exercises=[])
        answers={'README.md':f'# {lessons[lessonid]["title"]}\n\nРаспа́куй весь архив, чтобы сохранить структуру папок. Решения пронумерованы как задания. Если есть index.html, открой его браузером. Если есть solution.md, начни с него. Все HTML-примеры используют локальные файлы.\n'}
        assert len(draft['exercises'])==8,n
        for j,ex in enumerate(draft['exercises'],1):
            assert set(ex)=={'title','body','files'} and ex['files'] and ex['title'].strip(),(n,j)
            files={path:value.rstrip()+'\n' for path,value in ex['files'].items()}
            assert all(sane_path(name) and value.strip() for name,value in files.items()),(n,j,list(files))
            group['exercises'].append(dict(title=f'{j:02}. {ex["title"].strip()}',
                         body=ex['body'].strip(),solution=solution_view(files),solutionLanguage='plaintext'))
            answers.update({f'{j:02}/{p}':s for p,s in files.items()})
        assets=source/f'{n}-assets'
        if assets.is_dir():
            for asset in sorted(assets.rglob('*')):
                if asset.is_file():
                    name=asset.relative_to(assets).as_posix()
                    assert sane_path(name) and name.startswith('vendor/'),name
                    answers[name]=asset.read_text('utf-8')
        (out/'tasks.md').write_text(worksheet(lessons[lessonid]['title'],group),encoding='utf-8')
        zip_entries(out/'tasks-solutions.zip',answers)
        data[lessonid]={'tasks':group}
    (target/f'{block}.json').write_text(json.dumps({'lessons':data},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def validate_later_web(manifest,lessons,public,pack_file,check_text,counts,archives):
    block=manifest.stem
    public.add(manifest)
    raw=json.loads(manifest.read_text('utf-8'))
    assert set(raw)=={'lessons'}
    groups=raw['lessons']
    assert list(groups)==[f'web-development-lesson-{n}' for n in BLOCKS[block]]
    for n,(lessonid,pack) in zip(BLOCKS[block],groups.items()):
        assert lessonid in lessons and set(pack) in ({'tasks'}, {'tasks','extra','projects'})
        task=pack['tasks']
        assert set(task)=={'taskTitle','taskPath','solutionPath','intro','exercises'}
        assert task['taskTitle']=='Практические задания' and task['intro'].strip()
        stem=f'lesson-packs/{block}/{n}/'
        assert (task['taskPath'],task['solutionPath'])==(stem+'tasks.md',stem+'tasks-solutions.zip')
        validate_one(n,lessons[lessonid],task,pack_file,check_text,archives)
        if 'extra' in pack:
            validate_supplement(n,pack,stem,pack_file,check_text,archives)
            counts['exercises']+=len(pack['extra']['exercises'])
            counts['projects']+=len(pack['projects'])
        counts['lessons']+=1
        counts['exercises']+=len(task['exercises'])


def supplemental_worksheet(group):
    return '# Дополнительные задания\n\n'+'\n\n'.join(
        f'### {x["title"]}\n\n{x["body"]}' for x in group['exercises'])+'\n'


def project_worksheet(item):
    return f'# {item["title"]}\n\n{item["body"]}\n'


def validate_supplement(n,pack,stem,pack_file,check_text,archives):
    group=pack['extra']
    assert set(group)=={'taskTitle','taskPath','solutionPath','exercises'}
    assert group['taskTitle']=='Дополнительные задания'
    assert (group['taskPath'],group['solutionPath'])==(stem+'extras.md',stem+'extras-solutions.zip')
    worksheet=pack_file(group['taskPath'],'.md').read_text('utf-8')
    assert worksheet==supplemental_worksheet(group)
    assert len(group['exercises'])==4 and len({row['title'] for row in group['exercises']})==4
    files=supplement_files(n,group['solutionPath'],pack_file,check_text,archives)
    prefixes=tuple(f'{j:02}/' for j in range(1,5))
    assert all(name=='README.md' or name.startswith(prefixes) or (n==35 and name in {'vendor/bootstrap.min.css','vendor/LICENSE.txt'}) for name in files),n
    for j,item in enumerate(group['exercises'],1):
        assert set(item)=={'title','body','solution','solutionLanguage'}
        assert item['title'].startswith(f'{j:02}. ') and '**Самопроверка:**' in item['body']
        prefix=f'{j:02}/'
        subset={name.removeprefix(prefix):data for name,data in files.items() if name.startswith(prefix) and not name.startswith(prefix+'vendor/')}
        assert subset and item['solution']==solution_view(subset) and item['solutionLanguage']=='plaintext',(n,j)
        assert item['solution'].strip() not in worksheet
    project,=pack['projects']
    assert set(project)=={'title','body','taskPath','projectPath','solution','solutionLanguage'}
    assert (project['taskPath'],project['projectPath'])==(stem+'project.md',stem+'project-solutions.zip')
    worksheet=pack_file(project['taskPath'],'.md').read_text('utf-8')
    assert worksheet==project_worksheet(project) and '## Как проверить результат' in worksheet
    files=supplement_files(n,project['projectPath'],pack_file,check_text,archives)
    if n==20 and 'git-lab.sh' in files:
        assert files.pop('git-lab.sh')==pack_file(stem+'git-lab.sh','.sh').read_text('utf-8'),n
    if project['solution']!=solution_view({k:v for k,v in files.items() if not k.startswith('vendor/')}):
        assert project['solution']==solution_view({k:v for k,v in files.items() if k!='README.md' and not k.startswith('vendor/')}),n
    assert project['solutionLanguage']=='plaintext' and project['solution'].strip() not in worksheet


def supplement_files(n,archive,pack_file,check_text,archives):
    f=pack_file(archive,'.zip')
    archives.add(f)
    with ZipFile(f) as z:
        names=z.namelist()
        assert z.testzip() is None and 'README.md' in names and len(set(k.lower() for k in names))==len(names),n
        assert all(sane_path(name) for name in names),n
        files={}
        pages={}
        for name in names:
            value=z.read(name)
            check_text(name,value)
            files[name]=value.decode('utf-8')
            if name.endswith('.html'):
                code=files[name]
                assert re.match(r'<!doctype html>',code,re.I) and re.search(r'charset=["\']?utf-8',code,re.I),(n,name)
                parser=ExampleHtml()
                parser.feed(code)
                pages[name]=parser
        for name,page in pages.items():
            for ref in page.refs:
                rel,sep,frag=ref.partition('#')
                dst=posixpath.normpath(posixpath.join(posixpath.dirname(name),rel.split('?')[0])) if rel else name
                assert dst in files and (not sep or not frag or (dst in pages and frag in pages[dst].ids)),(n,name,ref)
        return files


def validate_one(num,lesson,task,pack_file,check_text,archives):
    md=pack_file(task['taskPath'],'.md').read_text('utf-8')
    f=pack_file(task['solutionPath'],'.zip')
    archives.add(f)
    assert md==worksheet(lesson['title'],task)
    assert len(task['exercises'])==8 and len({x['title'].split('. ',1)[1] for x in task['exercises']})==8
    with ZipFile(f) as z:
        names=z.namelist()
        assert z.testzip() is None and len(set(n.lower() for n in names))==len(names)
        assert 'README.md' in names and all(sane_path(n) for n in names),(num,names)
        parts={}
        pages={}
        for name in names:
            assert name=='README.md' or re.match(r'^0[1-8]/',name) or (num==35 and name in {'vendor/bootstrap.min.css','vendor/LICENSE.txt'}),(num,name)
            data=z.read(name)
            check_text(name,data)
            parts[name]=data.decode('utf-8')
            if name.endswith('.html'):
                code=parts[name]
                assert re.match(r'<!doctype html>',code,re.I) and re.search(r'charset=["\']?utf-8',code,re.I),(num,name)
                parser=ExampleHtml()
                parser.feed(code)
                pages[name]=parser
        for name,page in pages.items():
            for ref in page.refs:
                rel,sep,frag=ref.partition('#')
                dst=posixpath.normpath(posixpath.join(posixpath.dirname(name),rel.split('?')[0])) if rel else name
                assert dst in parts and (not sep or not frag or (dst in pages and frag in pages[dst].ids)),(num,name,ref)
        for j,item in enumerate(task['exercises'],1):
            assert set(item)=={'title','body','solution','solutionLanguage'}
            assert item['title'].startswith(f'{j:02}. ') and '**Проверка:**' in item['body']
            assert item['solutionLanguage']=='plaintext'
            prefix=f'{j:02}/'
            files={name.removeprefix(prefix):parts[name] for name in names if name.startswith(prefix)}
            assert files and item['solution']==solution_view(files),(num,j)
            assert item['solution'].strip() not in md,(num,j)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('block',choices=BLOCKS)
    parser.add_argument('source',type=Path)
    args=parser.parse_args()
    build(args.block,args.source,Path('public-content'))
