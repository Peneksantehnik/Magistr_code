"""Importer and structural validation for the authored blocks 09 and 10."""
from io import BytesIO
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
from collections import Counter
import ast
import json
import re
import sys

from import_lesson_pack import make_zip, strip_title

RANGES={9:range(47,52), 10:range(52,58)}
GROUPS=(('tasks','Практические задания','Задания'),('extra','Дополнительные задания','Доп. задания'))
TEXT_SUFFIX={'.py','.txt','.md','.json','.csv','.html','.css'}
MEDIA_SUFFIX={'.png','.wav'}
B9_TEST='Исправленное решение/program.py'
STARTER='Исходные учебные файлы'

def parts(text,number):
    cells=[]
    fence=None
    current=None
    for line in text.splitlines(keepends=True):
        marker=re.match(r'^ {0,3}(`{3,}|~{3,})(.*)$',line.rstrip('\r\n'))
        if marker:
            seq,tail=marker.groups()
            if fence is None:
                fence=seq
            elif seq[0]==fence[0] and len(seq)>=len(fence) and not tail.strip():
                fence=None
        h=re.fullmatch(fr'## ({number}\.(?:[PA])?\d{{2}}\. .+?)\s*',line) if fence is None else None
        if h:
            current={'title':h.group(1),'body':''}
            cells.append(current)
        elif current is not None:
            current['body']+=line
    assert fence is None and cells,number
    for cell in cells:
        cell['body']=cell['body'].strip()
        assert cell['body'],cell['title']
    assert len({code(x) for x in cells})==len(cells),number
    return cells

def code(card):
    x=card['title'].split('.')
    return '.'.join(x[:2]) if x[1].isdigit() else x[1]

def solution_member(card,number):
    sub=B9_TEST if number==51 else 'solution.py' if number<51 else 'main.py'
    return f'{code(card)}/{sub}'

def check_names(z):
    names=z.namelist()
    assert len(set(names))==len(names) and z.testzip() is None
    for name in names:
        path=PurePosixPath(name)
        assert not path.is_absolute() and '..' not in path.parts and '\\' not in name
        assert not re.search(r'[\x00-\x1f:*?<>|"]',name),name
        assert not any(x.startswith('.') or x=='__pycache__' for x in path.parts),name
        assert z.getinfo(name).file_size<4_000_000 and (z.getinfo(name).external_attr>>28)!=10,name

def probe_paths(members):
    return [x for x in sorted(members) if PurePosixPath(x).suffix in TEXT_SUFFIX|MEDIA_SUFFIX]

def import_late(root,drive,source,block):
    pk=root/'lesson-packs'
    key=f'block-{block:02}'
    assert not (pk/key).exists() and not (pk/(key+'.json')).exists(),key
    lessons={}
    def write(path,b,group=None,title=None):
        target=pk/key/path
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(b)
        if title:
            dest=drive/str(path).split('/')[0]/group/title
            dest.parent.mkdir(parents=True,exist_ok=True)
            assert not dest.exists(),dest
            dest.write_bytes(b)
        return target.relative_to(root).as_posix()
    with ZipFile(source) as source:
        check_names(source)
        names=source.namelist()
        folders=sorted({n.split('/')[0] for n in names if '/' in n})
        assert [int(f.split('.',1)[0]) for f in folders]==list(RANGES[block])
        for folder in folders:
            number=int(folder.split('.')[0])
            stem=f'{number}/'
            sections={}
            starters={n.split(f'/{STARTER}/',1)[1]:source.read(n) for n in names if n.startswith(folder+'/'+STARTER+'/') and not n.endswith('/')}
            for group,title,dest in GROUPS:
                md=source.read(f'{folder}/{title}.md')
                txt=md.decode('utf-8-sig')
                if block==10:
                    txt=re.sub(r'^\*\*Изображение результата:\*\* \[открыть\]\(Изображения/[PA][0-9]{2}\.png\)\.$',
                               'Пример изображения показан в карточке и приложен к архиву решений.',txt,flags=re.M)
                    md=txt.encode('utf-8')
                cards=parts(txt,number)
                use='практические' if group=='tasks' else 'дополнительные'
                sol_name=[n for n in names if n.startswith(folder+'/Решения '+use[:7]) and n.endswith('.zip')]
                assert len(sol_name)==1,(folder,use,sol_name)
                sol=source.read(sol_name[0])
                with ZipFile(BytesIO(sol)) as z:
                    check_names(z)
                    assert {n.split('/')[0] for n in z.namelist()}=={code(x) for x in cards}
                    for i,x in enumerate(cards,1):
                        x['solution']=z.read(solution_member(x,number)).decode('utf-8-sig')
                        picture=f'{folder}/Изображения/{code(x)}.png'
                        member=f'{code(x)}/Результат.png'
                        if member in z.namelist():
                            if picture in names: assert source.read(picture)==z.read(member)
                            x['previewPath']=write(stem+f'{group}-{i}.png',z.read(member))
                g={'taskTitle':title,'taskPath':write(stem+group+'.md',md,dest,title+'.md'),
                   'solutionPath':write(stem+group+'-solutions.zip',sol,dest,title+' — решение.zip'),'exercises':cards}
                intro=re.split(fr'^## {number}\.',txt,maxsplit=1,flags=re.M)[0].partition('\n')[2].strip()
                if intro:
                    g['intro']=intro
                ids={code(x) for x in cards}
                selected={n:b for n,b in starters.items() if '/' not in n or n.split('/')[0] in ids}
                if selected:
                    g['assetsPath']=write(stem+group+'-assets.zip',make_zip(selected),dest,STARTER+'.zip')
                    g['assetsLabel']='Скачать учебные файлы'
                sections[group]=g
            projects=[]
            outlines=[n for n in names if n.startswith((folder+'/Проекты/',folder+'/Итоговые проекты/')) and n.endswith('/Техническое задание.md')]
            for j,n in enumerate(sorted(outlines),1):
                prefix=n.removesuffix('Техническое задание.md')
                md=source.read(n).replace(
                    'Изображение, полученное из эталонной программы: [Результат.png](Результат.png).'.encode(),
                    'Пример изображения показан в карточке и приложен к архиву проекта.'.encode())
                title,body=strip_title(md.decode('utf-8-sig'))
                files={}
                starter={}
                if block==10:
                    marker=prefix+'Эталон/'
                    files={x.removeprefix(marker):source.read(x) for x in names if x.startswith(marker) and not x.endswith('/')}
                    marker=prefix+'Исходные файлы/'
                    starter={x.removeprefix(marker):source.read(x) for x in names if x.startswith(marker) and not x.endswith('/')}
                else:
                    files={x.removeprefix(prefix):source.read(x) for x in names if x.startswith(prefix) and not x.endswith('/') and x!=n}
                    if number==51:
                        starter={'program.py':files['Ошибочный исходник/program.py']}
                        files['README.md']=('Запусти `python -m unittest -v` отдельно в двух папках. В «Ошибочный исходник» тесты должны выявить ошибку; в «Исправленное решение» все тесты должны пройти. Для ручной проверки выполни `python program.py`.\n').encode()
                    else:
                        starter={name:files[name] for name in ('sample.png','requirements.txt') if name in files}
                        requirements='Установи зависимости: `python -m pip install -r requirements.txt`.\n\n' if 'requirements.txt' in files else ''
                        files['README.md']=f'# {title}\n\n{requirements}Запуск: `python main.py`. Автоматические тесты: `python -m unittest -v test_logic`.\n'.encode()
                files['Задание.md']=md
                assert sorted(files)==probe_paths(files)
                entry=B9_TEST if number==51 else 'main.py'
                slug=stem+f'project-{j}'
                # Retain exact heading in the task document and use the same title on the card/Drive.
                title=title.strip()
                asset_prefix=title
                project={'title':title,'body':body,'solution':files[entry].decode('utf-8-sig'),
                         'taskPath':write(slug+'.md',md),'projectPath':write(slug+'.zip',make_zip(files),'Проекты',asset_prefix+'.zip')}
                image=next((x for x in ('Результат.png','result.png') if x in files),None)
                if image:
                    display=prefix+'Результат.png'
                    if display in names: assert source.read(display)==files[image]
                    project['previewPath']=write(slug+'.png',files[image])
                if starter:
                    starter['Задание.md']=md
                    starter['README.md']='Материалы для самостоятельной работы. Открой «Задание.md».\n'.encode()
                    project['starterPath']=write(slug+'-starter.zip',make_zip(starter),'Проекты',asset_prefix+' — стартовый комплект.zip')
                projects.append(project)
            assert projects,folder
            sections['projects']=projects
            lessons[f'python-lesson-{number}']=sections
    (pk/(key+'.json')).write_text(json.dumps({'lessons':lessons},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return {'lessons':len(lessons),'exercises':sum(len(l[g]['exercises']) for l in lessons.values() for g,_,_ in GROUPS),
            'projects':sum(len(l['projects']) for l in lessons.values())}

IMPORTS={'main','program','PIL','pathlib','unittest','json','urllib.request','urllib.error',
         'tempfile','os','shutil','time','tkinter','threading','queue','re','difflib','sys',
         'math','turtle','types','random','csv','wave','struct','html','hashlib'}
NO_CALLS={'eval','exec','compile','__import__','breakpoint','inputhook','system','popen',
          'rmtree','unlink','rmdir','remove','chmod','symlink','readlink','connect','getenv','environ'}

def verify_member(name,data,check_text,media):
    file=PurePosixPath(name)
    suffix=file.suffix
    assert suffix in TEXT_SUFFIX|MEDIA_SUFFIX,name
    assert file.name not in {'Проверка.md','Протокол тестов.json'},name
    if suffix=='.png':
        media(name,data)
        return
    if suffix=='.wav':
        assert data[:4]==b'RIFF' and data[8:12]==b'WAVE',name
        return
    check_text(name,data)
    if file.name=='requirements.txt':
        assert data.decode('utf-8-sig').strip() in {'Pillow','Pillow>=10.1'},name
    if suffix=='.html':
        body=data.decode().lower()
        assert not re.search(r'<\s*(?:script|iframe|object|embed|form|base|img|link|video)\b|\son[a-z]+\s*=|(?:https?:|javascript:|data:|//)',body),name
    if suffix!='.py':
        return
    tree=ast.parse(data)
    for x in ast.walk(tree):
        if isinstance(x,ast.Import):
            assert all(y.name in IMPORTS for y in x.names),name
            assert file.name.startswith('test_') or not any(y.name in {'os','shutil','tempfile'} for y in x.names),name
        if isinstance(x,ast.ImportFrom):
            assert x.module in IMPORTS and not x.level,name
        if isinstance(x,ast.Call):
            func=x.func
            if isinstance(func,ast.Name):
                assert func.id not in NO_CALLS,name
            if isinstance(func,ast.Attribute) and func.attr in NO_CALLS:
                allowed=(func.attr=='connect' and name=='48.02/solution.py' and ast.unparse(func.value)=='m') or (
                    func.attr=='remove' and ast.unparse(func.value) in {
                    'self.cards','other.cards','r','s','s.members','self.parcels','self.waiting','c',
                    'self.shots','self.registered','self.names',"state['cells']"})
                assert allowed,(name,ast.unparse(func))
        if isinstance(x,ast.Constant) and isinstance(x.value,str) and re.search(r'https?://',x.value):
            assert x.value=='http://127.0.0.1:11434/api/chat',name

def validate_document(document,block,valid_lessons,pack_file,pack_preview,pack_archives,pack_counts,check_text,media):
    assert set(document)=={'lessons'}
    assert set(document['lessons'])=={f'python-lesson-{i}' for i in RANGES[block]}
    def archive(path):
        f=pack_file(path,'.zip')
        pack_archives.add(f)
        bundle=ZipFile(f)
        check_names(bundle)
        for n in bundle.namelist():
            verify_member(n,bundle.read(n),check_text,media)
        return bundle
    for lid,lesson in document['lessons'].items():
        assert lid in valid_lessons and set(lesson)=={'tasks','extra','projects'}
        number=int(lid.rsplit('-',1)[1])
        pack_counts['lessons']+=1
        for key,title,_ in GROUPS:
            g=lesson[key]
            assert set(g)<={'taskTitle','taskPath','solutionPath','exercises','intro','assetsPath','assetsLabel'}
            assert g['taskTitle']==title and ('assetsPath' in g)==('assetsLabel' in g)
            original=pack_file(g['taskPath'],'.md').read_text('utf-8-sig')
            assert [{k:v for k,v in x.items() if k in ('title','body')} for x in g['exercises']]==parts(original,number)
            if 'intro' in g:
                assert g['intro']==re.split(fr'^## {number}\.',original,maxsplit=1,flags=re.M)[0].partition('\n')[2].strip()
            with archive(g['solutionPath']) as sol:
                assert {n.split('/')[0] for n in sol.namelist()}=={code(x) for x in g['exercises']}
                for card in g['exercises']:
                    assert set(card)<={'title','body','solution','previewPath'}
                    orig=sol.read(solution_member(card,number))
                    assert card['solution']==orig.decode('utf-8-sig')
                    image=pack_preview(card)
                    if image: assert image.read_bytes()==sol.read(code(card)+'/Результат.png')
            if 'assetsPath' in g:
                assert g['assetsLabel']=='Скачать учебные файлы'
                with archive(g['assetsPath']) as starter:
                    assert starter.namelist() and not any('test_' in n or 'Исправленное решение' in n for n in starter.namelist())
                    if number==51:
                        with ZipFile(pack_file(g['solutionPath'],'.zip')) as sol:
                            assert set(starter.namelist())=={code(x)+'/program.py' for x in g['exercises']}
                            for name in starter.namelist():
                                assert starter.read(name)==sol.read(name.replace('/','/Ошибочный исходник/',1))
            pack_counts['exercises']+=len(g['exercises'])
        assert lesson['projects']
        titles=set()
        for project in lesson['projects']:
            assert set(project)-{'starterPath','previewPath'}=={'title','body','taskPath','projectPath','solution'}
            task=pack_file(project['taskPath'],'.md').read_bytes()
            assert (project['title'],project['body'])==strip_title(task.decode('utf-8-sig'))
            assert project['title'] not in titles
            titles.add(project['title'])
            with archive(project['projectPath']) as sol:
                assert sol.read('Задание.md')==task and sol.read('README.md').strip()
                assert project['solution']==sol.read(B9_TEST if number==51 else 'main.py').decode('utf-8-sig')
                if number==51:
                    assert {'Ошибочный исходник/program.py','Ошибочный исходник/test_program.py',
                            'Исправленное решение/test_program.py'}<=set(sol.namelist())
                image=pack_preview(project)
                if image:
                    assert image.read_bytes()==sol.read('Результат.png' if 'Результат.png' in sol.namelist() else 'result.png')
                if 'starterPath' in project:
                    with archive(project['starterPath']) as starter:
                        assert starter.read('Задание.md')==task and starter.read('README.md').strip()
                        for n in set(starter.namelist())-{'Задание.md','README.md'}:
                            assert not PurePosixPath(n).name.startswith('test_'),n
                            reference='Ошибочный исходник/'+n if number==51 else n
                            assert starter.read(n)==sol.read(reference),n
            pack_counts['projects']+=1

if __name__=='__main__':
    source,drive,block=sys.argv[1:]
    print(import_late(Path('public-content'),Path(drive),source,int(block)))
