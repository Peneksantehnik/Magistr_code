"""Convert the approved source ZIP into lesson cards and original downloads."""
from io import BytesIO
from pathlib import Path, PurePosixPath
import hashlib
import json
import re
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

BLOCK_01 = {
    '01. Знакомство с Python': '1',
    '02. Переменные': '2',
    '03. Работа с целыми числами': '3',
    '04. Самостоятельная практика и отладка': '4',
}

BLOCK_02 = {
    '05. Черепашья графика': ('5', '5'),
    '06. Функции': ('6', '6'),
    '07. Условия': ('7', '7'),
    '08. Вложенные условия и логические операторы': ('8', '8'),
    '09–10. Проект Текстовая игра': ('9–10','9-10'),
}

BLOCK_03 = {
    '11. Веб-скраппинг': ('11','11'),
    '12. Цикл for': ('12','12'),
    '13. Цикл while': ('13','13'),
    '14. Функции': ('14','14'),
    '15. Кибербезопасность': ('15','15'),
    '16. Интерактивные программы': ('16','16'),
}
BLOCK_04 = {
    '18. Git — система контроля версий': '18',
    '19. Проекты по изученному материалу': '19',
    '20. Управление компоновкой': '20',
    '21. Кнопки': '21',
    '22. Самостоятельный проект — приложение': '22',
}
BLOCK_05 = {
    '27. Строки': ('27','27'),
    '28. Списки': ('28','28'),
    '29. Самостоятельные задания — списки': ('29','29'),
}
BLOCK_06 = {
    '30. Работа с файлами': '30',
    '31. Диапазоны': '31',
    '32. Массивы': '32',
    '33. Самостоятельные задания — списки': '33',
    '34. Создание GIF-анимации Python': '34',
    '35. Словари': '35',
    '36. Обработка ошибок': '36',
}
BLOCK_07 = {
    '37. Создание веб-приложений': '37',
    '38. Таймеры': '38',
    '39. Создание простых игр': '39',
    '40. Telegram-bot — основы': '40',
    '41. Telegram-bot — диалоги': '41',
    '42. Работа с файлами — Office, PDF': '42',
}
BLOCK_08 = {
    '43. Рекурсия': '43',
    '44. Множества': '44',
    '45. Работа с данными': '45',
    '46. Крестики-нолики': '46',
}
HTML_FIXTURES = {'festival.html','broken.html','festival_new.html'}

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
        match = re.fullmatch(r'## ([PA]?\d{2}\. .+?)\s*',line) if fence is None else None
        if match:
            current = {'title':match.group(1), 'body':''}
            records.append(current)
        elif current is not None:
            current['body'] += line
    assert fence is None, 'Unclosed code fence'
    for item in records:
        item['body'] = item['body'].strip()
        assert item['title'] and item['body']
    assert [int(item['title'].split('.')[0].lstrip('PA')) for item in records] == list(range(1,len(records)+1))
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

def import_pack(source, block_number):
    p=Path('public-content')
    pack_dir=p/'lesson-packs'
    block_key=f'block-{block_number:02d}'
    assert not (pack_dir/f'{block_key}.json').exists(), 'Refusing to overwrite an existing pack'
    assert not (pack_dir/block_key).exists(), 'Refusing to overwrite an existing asset directory'
    pack_dir.mkdir(exist_ok=True)
    lessons={}
    def write(dest, content):
        path=pack_dir/block_key/dest
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(content)
        return path.relative_to(p).as_posix()
    sources={x:(y,y) for x,y in BLOCK_01.items()} if block_number==1 else {2:BLOCK_02,3:BLOCK_03,5:BLOCK_05}[block_number]
    with ZipFile(source) as z:
        names=z.namelist()
        assert len(names)==len(set(names)) and z.testzip() is None
        assert all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and chr(92) not in n for n in names)
        for folder,(key,slug) in sources.items():
            lesson_id=f'python-lesson-{key}'
            result={}
            for group,title,sol_prefix,image_prefix in (
                ('tasks','Практические задания','практических','Практические'),
                ('extra','Дополнительные задания','дополнительных','Дополнительные'),
            ):
                part=z.read(f'{folder}/{title}.md')
                md=get_text(part)
                exercises=md_parts(md)
                entry={'taskTitle':title,'taskPath':write(f'{slug}/{group}.md',part),'exercises':exercises}
                if block_number==5:
                    entry['intro']=md.split('\n## 01. ',1)[0].partition('\n')[2].strip()
                if key=='11':
                    fixtures={f'Учебные HTML/{filename}':z.read(f'{folder}/Учебные HTML/{filename}') for filename in sorted(HTML_FIXTURES)}
                    entry['assetsPath']=write(f'{slug}/{group}-assets.zip',make_zip(fixtures))
                    entry['intro']=md.split('\n## 01. ',1)[0].partition('\n')[2].strip()
                sol=f'{folder}/Решения {sol_prefix} заданий.zip'
                if sol in names:
                    raw=z.read(sol)
                    with ZipFile(BytesIO(raw)) as solution:
                        assert solution.testzip() is None
                        expected={f'{i:02d}.py' for i in range(1,len(exercises)+1)}
                        members=solution.namelist()
                        assert len(members)==len(set(members)) and expected<=set(members)
                        if key=='11':
                            assert set(members)-expected <= HTML_FIXTURES|{'Запуск.txt'}
                            for filename in set(members)&HTML_FIXTURES:
                                assert solution.read(filename)==fixtures[f'Учебные HTML/{filename}']
                        else:
                            assert set(members)==expected
                        for i,exercise in enumerate(exercises,1):
                            exercise['solution']=get_text(solution.read(f'{i:02d}.py'))
                    entry['solutionPath']=write(f'{slug}/{group}-solutions.zip',raw)
                for i,exercise in enumerate(exercises,1):
                    suffix=' задания' if block_number==3 else ''
                    img=f'{folder}/Изображения/{image_prefix}{suffix} {i:02d}.png'
                    if img in names:
                        dest=f'{slug}/Изображения/{PurePosixPath(img).name}' if block_number==3 else f'{slug}/{group}-{i:02d}.png'
                        exercise['previewPath']=write(dest,z.read(img))
                result[group]=entry
            projects=[]
            for n in names:
                if not n.startswith(f'{folder}/Проекты/') or not n.endswith(('/Задание.md','/Условие.md')): continue
                raw=z.read(n)
                if block_number in (3,5):
                    raw=('\n'.join(re.sub(r'(?<! ) $','',line) for line in get_text(raw).split('\n'))).encode()
                title,body=strip_title(get_text(raw))
                project_root=n.rsplit('/',1)[0]
                original_name='solution.py' if f'{project_root}/solution.py' in names else 'main.py'
                program=z.read(f'{project_root}/{original_name}')
                prefix=f'{slug}/project-{len(projects)+1}'
                instructions=('# Как запустить\n\n1. Распакуйте архив.\n2. Откройте «Задание.md».\n'
                              '3. В терминале этой папки выполните `python solution.py`.\n'
                              '   На Windows, если команда не найдена, попробуйте `py solution.py`.\n')
                entry_script=original_name if block_number in (3,5) else 'solution.py'
                instructions=instructions.replace('solution.py',entry_script)
                bundle_files={'Задание.md':raw,entry_script:program,'README.md':instructions.encode()}
                if key=='11':
                    for filename in ('festival.html','requirements.txt'):
                        bundle_files[filename]=z.read(f'{project_root}/{filename}')
                    assert bundle_files['festival.html']==fixtures['Учебные HTML/festival.html']
                    assert bundle_files['requirements.txt'].strip()==b'beautifulsoup4'
                    bundle_files['README.md']=instructions.replace('3. В терминале', '3. Установите зависимость: `python -m pip install -r requirements.txt`.\n4. В терминале').encode()
                named_preview=block_number==3 and f'{project_root}/Результат.png' in names
                entry={'title':title,'body':body,'solution':get_text(program),'taskPath':write(prefix+('/Задание.md' if named_preview else '.md'),raw)}
                if f'{project_root}/Результат.png' in names:
                    preview=z.read(f'{project_root}/Результат.png')
                    bundle_files['Результат.png']=preview
                    entry['previewPath']=write(prefix+('/Результат.png' if named_preview else '.png'),preview)
                entry['projectPath']=write(prefix+'.zip',make_zip(bundle_files))
                projects.append(entry)
            if projects: result['projects']=projects
            lessons[lesson_id]=result
    block={'lessons':lessons}
    (pack_dir/f'{block_key}.json').write_text(json.dumps(block,ensure_ascii=False,indent=2)+'\n','utf-8')
    print('SHA-256 source:',hashlib.sha256(source.read_bytes()).hexdigest())
    print('Imported',len(lessons),'lessons,',sum(len(l[g]['exercises']) for l in lessons.values() for g in ('tasks','extra')),'exercises')

def import_block_four(source):
    public=Path('public-content')
    root=public/'lesson-packs'/'block-04'
    manifest=root.with_suffix('.json')
    assert not root.exists() and not manifest.exists()
    def write(path,data):
        dest=root/path
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(data)
        return dest.relative_to(public).as_posix()
    def markdown_bytes(raw):
        return ('\n'.join(re.sub(r'(?<! ) $','',line) for line in get_text(raw).split('\n'))).encode()
    lesson_packs={}
    with ZipFile(source) as z:
        names=z.namelist()
        assert len(names)==len(set(names)) and z.testzip() is None
        assert all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and chr(92) not in n for n in names)
        for folder,num in BLOCK_04.items():
            pack={}
            git_lesson=num=='18'
            guide=f'{folder}/Запуск.md'
            for label,title,letter in [('tasks','Практические задания','P'),('extra','Дополнительные задания','A')]:
                raw=markdown_bytes(z.read(f'{folder}/{title}.md'))
                md=get_text(raw)
                cards=md_parts(md)
                assert [x['title'].split('.',1)[0] for x in cards]==[f'{letter}{i:02d}' for i in range(1,len(cards)+1)]
                sol=z.read(f'{folder}/Решения {title.lower()}.zip')
                item={'taskTitle':title,'taskPath':write(f'{num}/{label}.md',raw),
                      'solutionPath':write(f'{num}/{label}-solutions.zip',sol),'exercises':cards}
                item['intro']=get_text(z.read(guide)).strip() if guide in names else md.split(f'\n## {letter}01. ',1)[0].partition('\n')[2].strip()
                graphics={}
                with ZipFile(BytesIO(sol)) as answers:
                    assert answers.testzip() is None
                    expected=set()
                    for i,card in enumerate(cards,1):
                        cid=f'{letter}{i:02d}'
                        code_name=f'{cid}/Решение.sh' if git_lesson else cid+'.py'
                        expected.add(code_name)
                        if git_lesson:
                            expected.add(f'{cid}/README.md')
                            card['solutionLanguage']='bash'
                        card['solution']=get_text(answers.read(code_name))
                        png=f'Изображения/{cid}.png'
                        if f'{folder}/{png}' in names:
                            graphics[png]=z.read(f'{folder}/{png}')
                            card['previewPath']=write(f'{num}/{png}',graphics[png])
                    assert len(answers.namelist())==len(expected) and set(answers.namelist())==expected
                if graphics:
                    item['assetsPath']=write(f'{num}/{label}-assets.zip',make_zip(graphics))
                    item['assetsLabel']='Скачать изображения'
                pack[label]=item
            projects=[]
            for n in names:
                if not n.startswith(f'{folder}/Проекты/') or not n.endswith('/Условие.md'): continue
                raw=markdown_bytes(z.read(n))
                title,body=strip_title(get_text(raw))
                project_root=n.rsplit('/',1)[0]
                script='Решение.sh' if git_lesson else 'main.py'
                program=z.read(f'{project_root}/{script}')
                dest=f'{num}/project-{len(projects)+1}'
                preview_name='Результат.png'
                has_preview=f'{project_root}/{preview_name}' in names
                project={'title':title,'body':body,'solution':get_text(program),
                         'taskPath':write(dest+'/Задание.md',raw)}
                if git_lesson:
                    project['solutionLanguage']='bash'
                    instruction='# Как запустить\n\nРаспакуйте архив и откройте Git Bash. Выполните `bash Решение.sh`. Скрипт работает в отдельном временном учебном репозитории и не подключается к сети.\n'
                else:
                    instruction='# Как запустить\n\nРаспакуйте архив, откройте «Задание.md» и выполните `python main.py` из этой папки. На Windows можно использовать `py main.py`.\n'
                bundle={'Задание.md':raw,script:program,'README.md':instruction.encode()}
                if has_preview:
                    bundle[preview_name]=z.read(f'{project_root}/{preview_name}')
                    project['previewPath']=write(dest+'/'+preview_name,bundle[preview_name])
                if f'{project_root}/Зависимости.md' in names:
                    bundle['Зависимости.md']=markdown_bytes(z.read(f'{project_root}/Зависимости.md'))
                    bundle['README.md']+= '\nДля этого проекта нужна стандартная библиотека Tkinter: `python -m tkinter` проверит установку.\n'.encode()
                project['projectPath']=write(dest+'.zip',make_zip(bundle))
                projects.append(project)
            pack['projects']=projects
            lesson_packs[f'python-lesson-{num}']=pack
    manifest.write_text(json.dumps({'lessons':lesson_packs},ensure_ascii=False,indent=2)+'\n','utf-8')
    print('SHA-256 source:',hashlib.sha256(source.read_bytes()).hexdigest())
    print('Imported',len(lesson_packs),'lessons,',sum(len(l[g]['exercises']) for l in lesson_packs.values() for g in ('tasks','extra')),'exercises')

def import_block_six(source):
    public=Path('public-content')
    root=public/'lesson-packs'/'block-06'
    manifest=root.with_suffix('.json')
    assert not root.exists() and not manifest.exists()
    def write(path,data):
        dest=root/path
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(data)
        return dest.relative_to(public).as_posix()
    def markdown_bytes(raw):
        return ('\n'.join(re.sub(r'(?<! ) $','',line) for line in get_text(raw).split('\n'))).encode()
    lesson_packs={}
    with ZipFile(source) as z:
        names=z.namelist()
        assert len(names)==len(set(names)) and z.testzip() is None
        assert all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and chr(92) not in n for n in names)
        for folder,num in BLOCK_06.items():
            pack={}
            for label,title,form in [('tasks','Практические задания','практических'),('extra','Дополнительные задания','дополнительных')]:
                raw=markdown_bytes(z.read(f'{folder}/{title}.md'))
                md=get_text(raw)
                cards=md_parts(md)
                sol=z.read(f'{folder}/Решения {form} заданий.zip')
                item={'taskTitle':title,'taskPath':write(f'{num}/{label}.md',raw),
                      'solutionPath':write(f'{num}/{label}-solutions.zip',sol),'exercises':cards,
                      'intro':md.split('\n## 01. ',1)[0].partition('\n')[2].strip()}
                assets={}
                with ZipFile(BytesIO(sol)) as answers:
                    assert answers.testzip() is None
                    assert len(answers.namelist())==len(set(answers.namelist()))
                    assert {x.rsplit('/',1)[0] for x in answers.namelist()}=={x['title'] for x in cards}
                    for card in cards:
                        fid=card['title']
                        card['solution']=get_text(answers.read(fid+'/main.py'))
                        sample=f'GIF/{title}/{fid}.gif'
                        if f'{folder}/{sample}' in names:
                            assets[sample]=z.read(f'{folder}/{sample}')
                            card['previewPath']=write(f'{num}/{sample}',assets[sample])
                        prefix=f'{folder}/Исходные учебные файлы/{title}/{fid}/'
                        for n in names:
                            if n.startswith(prefix):
                                member=n[len(prefix):]
                                data=z.read(n)
                                assert data==answers.read(f'{fid}/{member}')
                                assets[f'{fid}/{member}']=data
                if assets:
                    item['assetsPath']=write(f'{num}/{label}-assets.zip',make_zip(assets))
                    item['assetsLabel']='Скачать GIF' if num=='34' else 'Скачать учебные файлы'
                pack[label]=item
            projects=[]
            for n in names:
                if not n.startswith(f'{folder}/Проекты/') or not n.endswith('/Условие.md'): continue
                raw=markdown_bytes(z.read(n))
                title,body=strip_title(get_text(raw))
                project_root=n.rsplit('/',1)[0]
                program=z.read(f'{project_root}/main.py')
                dest=f'{num}/project-{len(projects)+1}'
                project={'title':title,'body':body,'solution':get_text(program),
                         'taskPath':write(dest+'/Задание.md',raw)}
                instruction='# Как запустить\n\nРаспакуйте архив в отдельную учебную папку, откройте «Задание.md» и выполните `python main.py` из этой папки. На Windows можно использовать `py main.py`.\n'
                bundle={'Задание.md':raw,'main.py':program}
                for entry in names:
                    if not entry.startswith(project_root+'/') or entry in (n,project_root+'/main.py'): continue
                    asset=entry.removeprefix(project_root+'/')
                    assert asset in {'Результат.gif','requirements.txt','sessions.txt','readings.txt'},asset
                    bundle[asset]=z.read(entry)
                    if asset=='Результат.gif':
                        project['previewPath']=write(dest+'/'+asset,bundle[asset])
                    if asset=='requirements.txt':
                        instruction+='\nПеред запуском установите зависимость: `python -m pip install -r requirements.txt`.\n'
                bundle['README.md']=instruction.encode()
                project['projectPath']=write(dest+'.zip',make_zip(bundle))
                projects.append(project)
            pack['projects']=projects
            lesson_packs[f'python-lesson-{num}']=pack
    manifest.write_text(json.dumps({'lessons':lesson_packs},ensure_ascii=False,indent=2)+'\n','utf-8')
    print('SHA-256 source:',hashlib.sha256(source.read_bytes()).hexdigest())
    print('Imported',len(lesson_packs),'lessons,',sum(len(l[g]['exercises']) for l in lesson_packs.values() for g in ('tasks','extra')),'exercises')

def import_block_seven(source):
    public=Path('public-content')
    root=public/'lesson-packs'/'block-07'
    manifest=root.with_suffix('.json')
    assert not root.exists() and not manifest.exists()
    def write(path,data):
        dest=root/path
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(data)
        return dest.relative_to(public).as_posix()
    def markdown_bytes(raw):
        return ('\n'.join(re.sub(r'(?<! ) $','',line) for line in get_text(raw).split('\n')).rstrip('\n')+'\n').encode()
    lesson_packs={}
    with ZipFile(source) as z:
        names=z.namelist()
        assert len(names)==len(set(names)) and z.testzip() is None
        assert all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and chr(92) not in n for n in names)
        for folder,num in BLOCK_07.items():
            pack={}
            for label,title,form in [('tasks','Практические задания','практических'),('extra','Дополнительные задания','дополнительных')]:
                raw=markdown_bytes(z.read(f'{folder}/{title}.md'))
                md=get_text(raw)
                cards=md_parts(md)
                sol=z.read(f'{folder}/Решения {form} заданий.zip')
                item={'taskTitle':title,'taskPath':write(f'{num}/{label}.md',raw),
                      'solutionPath':write(f'{num}/{label}-solutions.zip',sol),'exercises':cards,
                      'intro':md.split('\n## 01. ',1)[0].partition('\n')[2].strip()}
                assets={'README урока.md':markdown_bytes(z.read(f'{folder}/README.md'))}
                with ZipFile(BytesIO(sol)) as answers:
                    assert answers.testzip() is None
                    assert len(answers.namelist())==len(set(answers.namelist()))
                    assert {x.rsplit('/',1)[0] for x in answers.namelist()}=={x['title'] for x in cards}
                    for i,card in enumerate(cards,1):
                        fid=card['title']
                        card['solution']=get_text(answers.read(fid+'/main.py'))
                        images=sorted(x for x in answers.namelist() if x.startswith(fid+'/') and x.endswith('.png'))
                        if images:
                            card['previewPath']=write(f'{num}/{label}-{i:02d}.png',answers.read(images[0]))
                        prefix=f'{folder}/Исходные учебные файлы/{title}/{fid}/'
                        for n in names:
                            if n.startswith(prefix):
                                member=n[len(prefix):]
                                assert '/' not in member and member
                                assets[f'{fid}/{member}']=z.read(n)
                assert len(assets)>1
                item['assetsPath']=write(f'{num}/{label}-assets.zip',make_zip(assets))
                item['assetsLabel']='Скачать стартовый комплект'
                pack[label]=item
            projects=[]
            for n in names:
                if not n.startswith(f'{folder}/Проекты/') or not n.endswith('/Условие.md'): continue
                raw=markdown_bytes(z.read(n))
                title,body=strip_title(get_text(raw))
                project_root=n.rsplit('/',1)[0]
                program=z.read(f'{project_root}/main.py')
                dest=f'{num}/project-{len(projects)+1}'
                project={'title':title,'body':body,'solution':get_text(program),
                         'taskPath':write(dest+'/Задание.md',raw)}
                instruction='# Как запустить\n\nРаспакуйте архив в учебную папку, откройте «Задание.md» и выполните `python main.py` из этой папки. На Windows можно использовать `py main.py`.\n'
                bundle={'Задание.md':raw,'main.py':program}
                starter={'Задание.md':raw}
                for entry in names:
                    if not entry.startswith(project_root+'/') or entry in (n,project_root+'/main.py'): continue
                    asset=entry.removeprefix(project_root+'/')
                    if asset.startswith('Стартовый комплект/'):
                        member=asset.split('/',1)[1]
                        assert '/' not in member and member
                        starter[member]=z.read(entry)
                        continue
                    assert '/' not in asset
                    bundle[asset]=z.read(entry)
                    if asset.endswith('.png'):
                        project['previewPath']=write(dest+'/'+asset,bundle[asset])
                if num=='37': instruction+='\nОткройте http://127.0.0.1:8000. Сервер предназначен только для запуска на своём компьютере.\n'
                if num in ('40','41'): instruction+='\nПо умолчанию запускается локальный учебный чат без аккаунта, сети и токена. Не помещайте токен в исходники.\n'
                if 'requirements.txt' in bundle:
                    instruction+='\nПеред запуском установите зависимости: `python -m pip install -r requirements.txt`.\n'
                bundle['README.md']=instruction.encode()
                project['projectPath']=write(dest+'.zip',make_zip(bundle))
                assert 'README.md' in starter
                project['starterPath']=write(dest+'-starter.zip',make_zip(starter))
                projects.append(project)
            pack['projects']=projects
            lesson_packs[f'python-lesson-{num}']=pack
    manifest.write_text(json.dumps({'lessons':lesson_packs},ensure_ascii=False,indent=2)+'\n','utf-8')
    print('SHA-256 source:',hashlib.sha256(source.read_bytes()).hexdigest())
    print('Imported',len(lesson_packs),'lessons,',sum(len(l[g]['exercises']) for l in lesson_packs.values() for g in ('tasks','extra')),'exercises')

def import_block_eight(source):
    public=Path('public-content')
    root=public/'lesson-packs'/'block-08'
    manifest=root.with_suffix('.json')
    assert not root.exists() and not manifest.exists()
    def write(path,data):
        dest=root/path
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(data)
        return dest.relative_to(public).as_posix()
    def markdown_bytes(raw):
        return ('\n'.join(re.sub(r'(?<! ) $','',line) for line in get_text(raw).split('\n')).rstrip('\n')+'\n').encode()
    lesson_packs={}
    with ZipFile(source) as z:
        names=z.namelist()
        assert len(names)==len(set(names)) and z.testzip() is None
        assert all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and chr(92) not in n for n in names)
        for folder,num in BLOCK_08.items():
            pack={}
            for label,title,form in [('tasks','Практические задания','практических'),('extra','Дополнительные задания','дополнительных')]:
                raw=markdown_bytes(z.read(f'{folder}/{title}.md'))
                md=get_text(raw)
                cards=md_parts(md)
                sol=z.read(f'{folder}/Решения {form} заданий.zip')
                item={'taskTitle':title,'taskPath':write(f'{num}/{label}.md',raw),
                      'solutionPath':write(f'{num}/{label}-solutions.zip',sol),'exercises':cards,
                      'intro':md.split('\n## 01. ',1)[0].partition('\n')[2].strip()}
                assets={}
                with ZipFile(BytesIO(sol)) as answers:
                    assert answers.testzip() is None
                    assert len(answers.namelist())==len(set(answers.namelist()))
                    assert {x.rsplit('/',1)[0] for x in answers.namelist()}=={x['title'] for x in cards}
                    for i,card in enumerate(cards,1):
                        fid=card['title']
                        card['solution']=get_text(answers.read(fid+'/main.py'))
                        images=sorted(x for x in answers.namelist() if x.startswith(fid+'/') and x.endswith('.png'))
                        if images:
                            card['previewPath']=write(f'{num}/{label}-{i:02d}.png',answers.read(images[0]))
                        prefix=f'{folder}/Исходные учебные данные/{title}/{fid}/'
                        for n in names:
                            if n.startswith(prefix):
                                member=n[len(prefix):]
                                assert '/' not in member and member
                                assets[f'{fid}/{member}']=z.read(n)
                if assets:
                    item['assetsPath']=write(f'{num}/{label}-assets.zip',make_zip(assets))
                    item['assetsLabel']='Скачать учебные данные'
                pack[label]=item
            projects=[]
            for n in names:
                if not n.startswith(f'{folder}/Проекты/') or not n.endswith('/Техническое задание.md'): continue
                raw=markdown_bytes(z.read(n))
                title,body=strip_title(get_text(raw))
                project_root=n.rsplit('/',1)[0]
                program=z.read(f'{project_root}/main.py')
                dest=f'{num}/project-{len(projects)+1}'
                project={'title':title,'body':body,'solution':get_text(program),
                         'taskPath':write(dest+'/Задание.md',raw)}
                instruction='# Как запустить\n\nРаспакуйте архив в учебную папку, откройте «Задание.md» и выполните `python main.py` из этой папки. На Windows можно использовать `py main.py`.\n'
                bundle={'Задание.md':raw,'main.py':program}
                starter={'Задание.md':raw}
                for entry in names:
                    if not entry.startswith(project_root+'/') or entry in (n,project_root+'/main.py'): continue
                    asset=entry.removeprefix(project_root+'/')
                    assert '/' not in asset
                    bundle[asset]=z.read(entry)
                    if asset.endswith('.png'):
                        project['previewPath']=write(dest+'/'+asset,bundle[asset])
                starter_prefix=f'{folder}/Исходные учебные данные/Проекты/{PurePosixPath(project_root).name}/'
                for entry in names:
                    if entry.startswith(starter_prefix):
                        member=entry.removeprefix(starter_prefix)
                        assert member in {'start.py','data.csv','weather.csv'}
                        starter[member]=z.read(entry)
                if 'requirements.txt' in bundle:
                    instruction+='\nПеред запуском установите зависимости: `python -m pip install -r requirements.txt`.\n'
                bundle['README.md']=instruction.encode()
                project['projectPath']=write(dest+'.zip',make_zip(bundle))
                if len(starter)>1:
                    starter['README.md']='# Учебные данные\n\nРаспакуйте архив в учебную папку, откройте «Задание.md» и используйте start.py как шаблон чтения CSV.\n'.encode()
                    project['starterPath']=write(dest+'-starter.zip',make_zip(starter))
                projects.append(project)
            pack['projects']=projects
            lesson_packs[f'python-lesson-{num}']=pack
    manifest.write_text(json.dumps({'lessons':lesson_packs},ensure_ascii=False,indent=2)+'\n','utf-8')
    print('SHA-256 source:',hashlib.sha256(source.read_bytes()).hexdigest())
    print('Imported',len(lesson_packs),'lessons,',sum(len(l[g]['exercises']) for l in lesson_packs.values() for g in ('tasks','extra')),'exercises')

if __name__=='__main__':
    block=int(sys.argv[2]) if len(sys.argv)>2 else 1
    assert block in (1,2,3,4,5,6,7,8), 'Choose an existing block'
    if block==8:
        import_block_eight(Path(sys.argv[1]))
    elif block==7:
        import_block_seven(Path(sys.argv[1]))
    elif block==6:
        import_block_six(Path(sys.argv[1]))
    elif block==4:
        import_block_four(Path(sys.argv[1]))
    else:
        import_pack(Path(sys.argv[1]),block)
