"""Validate file identity and safety for the first-party PC worksheets."""
from zipfile import ZipFile

def validate_pc(document, lessons, materials, file, archives, counts, check_text):
    from import_lesson_pack import md_parts
    assert set(document)=={'lessons'} and document['lessons']
    index={x['earliestLessonId']:x for x in materials if x.get('worksheet')}
    assert len(index)==sum(bool(x.get('worksheet')) for x in materials)
    assert set(document['lessons'])==set(index)
    for lid, value in document['lessons'].items():
        assert lid in lessons and lessons[lid]['courseId']=='pc' and set(value)=={'tasks'}
        group=value['tasks']
        assert set(group)=={'taskTitle','taskPath','solutionPath','exercises'}
        assert group['taskTitle']=='Практические задания'
        task=file(group['taskPath'],'.md')
        answer=file(group['solutionPath'],'.zip')
        assert task.parent==answer.parent and task.parent.name==lid
        assert group['exercises'] and md_parts(task.read_text('utf-8'))==[
            {'title':item['title'],'body':item['body']} for item in group['exercises']]
        assert index[lid]['title']==group['exercises'][0]['title'].split('. ',1)[1]
        archives.add(answer)
        with ZipFile(answer) as z:
            assert z.testzip() is None and z.namelist()==['Решения.md']
            content=z.read('Решения.md')
            check_text('Решения.md',content)
            assert md_parts(content.decode('utf-8'))==[
                {'title':exercise['title'],'body':exercise['solution']} for exercise in group['exercises']]
        for x in group['exercises']:
            assert set(x)=={'title','body','solution','solutionLanguage'}
            assert x['solutionLanguage']=='markdown' and x['solution'].strip()
        counts['pc lessons']+=1
        counts['pc exercises']+=len(group['exercises'])
