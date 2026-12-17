"""Validate the public PC exercises and all downloads against the manifest."""
from zipfile import ZipFile
from build_pc_worksheets import paths, project_paths, solution_archive

LABELS={'tasks':'Практические задания','extra':'Дополнительные задания'}

def validate_pc(document, lessons, materials, file, archives, counts, check_text):
    from import_lesson_pack import md_parts
    assert set(document)=={'lessons'} and document['lessons']
    index={x['earliestLessonId']:x for x in materials if x.get('worksheet')}
    assert len(index)==sum(bool(x.get('worksheet')) for x in materials)
    assert set(document['lessons'])==set(index)
    names=set()
    for lid, value in document['lessons'].items():
        assert lid in lessons and lessons[lid]['courseId']=='pc'
        assert {'tasks','extra'} <= set(value) <= {'tasks','extra','projects'},lid
        for key,label in LABELS.items():
            group=value[key]
            assert set(group)=={'taskTitle','taskPath','solutionPath','exercises'}
            assert (group['taskPath'],group['solutionPath'])==paths(lid,key)
            assert group['taskTitle']==label
            task=file(group['taskPath'],'.md')
            answer=file(group['solutionPath'],'.zip')
            exercises=group['exercises']
            assert len(exercises)>=(4 if key=='tasks' else 2),lid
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
            assert set(project)=={'title','body','solution','solutionLanguage','taskPath','projectPath'}
            assert project['solutionLanguage']=='markdown'
            assert (project['taskPath'],project['projectPath'])==project_paths(lid,i)
            task=file(project['taskPath'],'.md')
            archive=file(project['projectPath'],'.zip')
            assert project['body'].strip() and project['solution'].strip()
            archives.add(archive)
            with ZipFile(archive) as z:
                assert z.testzip() is None and z.namelist()==['Задание.md','Эталон.md']
                assert task.read_bytes()==z.read('Задание.md')
                assert project['solution'] in z.read('Эталон.md').decode('utf-8')
                for name in z.namelist():
                    check_text(name,z.read(name))
            counts['pc projects']+=1
        counts['pc lessons']+=1
