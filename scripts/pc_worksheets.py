"""Validate the public PC exercises and all downloads against the manifest."""
from zipfile import ZipFile
from io import BytesIO
import re
from build_pc_worksheets import paths, project_paths, solution_archive, example_files, starter_path, starter_files

LABELS={'tasks':'Практические задания','extra':'Дополнительные задания'}

def verify_example(name,data,check_text):
    if name.endswith(('.docx','.xlsx','.sb3','.zip')):
        with ZipFile(BytesIO(data)) as archive:
            names=archive.namelist()
            assert archive.testzip() is None and len(names)==len(set(names)), name
            assert all(not n.startswith('/') and '\\' not in n and '..' not in n.split('/') for n in names)
            assert all(not re.search(r'(?:\.exe|\.bat|\.cmd|\.dll|vbaProject|embeddings/|ExternalLinks/)',n,re.I) for n in names)
            if name.endswith(('.docx','.xlsx')):
                assert '[Content_Types].xml' in names
                assert all(not re.search(rb'TargetMode=["\x27]External',archive.read(n),re.I) for n in names if n.endswith('.rels'))
            elif name.endswith('.sb3'):
                import json
                assert 'project.json' in names and all(re.fullmatch(r'[a-f0-9]{32}\.svg|project\.json',n) for n in names)
                project=json.loads(archive.read('project.json'))
                assert not project['extensions']
                for s in project['targets']:
                    for b in s['blocks'].values():
                        assert b['opcode'] in {'event_whenflagclicked','event_whenkeypressed','motion_gotoxy','looks_say','looks_switchcostumeto','looks_costume'}
                    for c in s['costumes']:
                        check_text(c['md5ext'],archive.read(c['md5ext']))
    elif name.endswith('.png'):
        assert data.startswith(b'\x89PNG\r\n\x1a\n')
    elif name.endswith('.pdf'):
        assert data.startswith(b'%PDF-') and not re.search(rb'/(?:JavaScript|Launch|EmbeddedFile)\b',data)
    elif name.endswith('.vox'):
        assert data.startswith(b'VOX ') and b'MAIN' in data[:16]
    elif name.endswith('.blend'):
        assert data.startswith(b'BLENDER')
    else:
        check_text(name,data)
        if name.endswith(('.html','.js')):
            assert not re.search(rb'(?:https?://|javascript:|\bfetch\b|XMLHttpRequest|sendBeacon|WebSocket|<iframe|<object|eval\s*\()',data,re.I)

def validate_pc(document, lessons, materials, file, archives, counts, check_text):
    from import_lesson_pack import md_parts
    assert set(document)=={'lessons'} and document['lessons']
    index={x['earliestLessonId']:x for x in materials if x.get('worksheet')}
    assert len(index)==sum(bool(x.get('worksheet')) for x in materials)
    assert set(document['lessons'])==set(index)
    names=set()
    for lid, value in document['lessons'].items():
        assert lid in lessons and lessons[lid]['courseId']=='pc'
        assert set(value)=={'tasks','extra','projects'} and value['projects'],lid
        for key,label in LABELS.items():
            group=value[key]
            required={'taskTitle','taskPath','solutionPath','exercises'}
            assert required <= set(group) <= required|{'assetsLabel','assetsPath'}
            assert ('assetsLabel' in group)==('assetsPath' in group)
            if 'assetsPath' in group:
                assert group['assetsPath']==starter_path(lid) and group['assetsLabel']=='Скачать учебные файлы'
                starter=file(group['assetsPath'],'.zip')
                archives.add(starter)
                extras=starter_files(lid)
                with ZipFile(starter) as z:
                    assert extras and z.testzip() is None and z.namelist()==list(extras)
                    for name,data in extras.items():
                        assert z.read(name)==data
                        verify_example(name,data,check_text)
                counts['pc starter packs']+=key=='tasks'
            assert (group['taskPath'],group['solutionPath'])==paths(lid,key)
            assert group['taskTitle']==label
            task=file(group['taskPath'],'.md')
            answer=file(group['solutionPath'],'.zip')
            exercises=group['exercises']
            assert len(exercises)>=(2 if key=='tasks' else 1),lid
            assert md_parts(task.read_text('utf-8'))==[
                {'title':item['title'],'body':item['body']} for item in exercises]
            archives.add(answer)
            with ZipFile(answer) as z:
                assert z.testzip() is None
                members=solution_archive(lid,group,z.read('Решения.md').decode('utf-8'))
                assert z.namelist()==list(members)
                for name, body in members.items():
                    assert z.read(name)==body.encode()
                    check_text(name,z.read(name))
                content=z.read('Решения.md')
                check_text('Решения.md',content)
                assert md_parts(content.decode('utf-8'))==[
                    {'title':exercise['title'],'body':exercise['solution']} for exercise in exercises]
            for i, exercise in enumerate(exercises,1):
                assert set(exercise)=={'title','body','solution','solutionLanguage'}
                assert exercise['solutionLanguage']=='markdown' and exercise['solution'].strip()
                assert exercise['title'].startswith(f'{i:02d}. '), (lid,key,exercise['title'])
                name=exercise['title'].split('. ',1)[1].strip().casefold()
                assert name not in names, (lid, name)
                names.add(name)
            counts['pc exercises' if key=='tasks' else 'pc extra exercises']+=len(exercises)
        assert index[lid]['title']==value['tasks']['exercises'][0]['title'].split('. ',1)[1]
        for i, project in enumerate(value.get('projects',[]),1):
            required={'title','body','solution','solutionLanguage','taskPath','projectPath'}
            assert required <= set(project) <= required|{'examples','previewName','previewPath'}
            assert project['solutionLanguage']=='markdown'
            assert (project['taskPath'],project['projectPath'])==project_paths(lid,i)
            task=file(project['taskPath'],'.md')
            archive=file(project['projectPath'],'.zip')
            assert project['body'].strip() and project['solution'].strip()
            archives.add(archive)
            with ZipFile(archive) as z:
                examples=example_files(lid,i,project)
                assert z.testzip() is None and z.namelist()==['Задание.md','Эталон.md',*examples]
                assert task.read_bytes()==z.read('Задание.md')
                assert project['solution'] in z.read('Эталон.md').decode('utf-8')
                for name in ('Задание.md','Эталон.md'):
                    check_text(name,z.read(name))
                for name,data in examples.items():
                    assert z.read(name)==data
                    verify_example(name,data,check_text)
                counts['pc project examples']+=bool(examples)
                assert ('previewPath' in project)==('previewName' in project)
                if 'previewPath' in project:
                    assert project['previewPath']==f'lesson-packs/pc/{lid}/Результат-{i:02d}.png'
                    assert file(project['previewPath'],'.png').read_bytes()==examples[project['previewName']]
                    counts['pc project previews']+=1

            counts['pc projects']+=1
        counts['pc lessons']+=1
