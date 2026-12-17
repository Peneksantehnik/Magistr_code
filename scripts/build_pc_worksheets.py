"""Generate the PC course downloads deterministically from the checked-in worksheet manifest."""
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

root=Path('public-content')
pack=root/'lesson-packs/pc-worksheets.json'
if not pack.is_file():
    raise SystemExit(0)

lessons={x['id']:x for x in json.loads((root/'data/lessons.json').read_text('utf-8')) if x['courseId']=='pc'}
data=json.loads(pack.read_text('utf-8'))['lessons']
for lid, content in data.items():
    if lid not in lessons or not re.fullmatch(r'pc-lesson-[0-9]{2}',lid):
        raise ValueError(f'Unexpected PC lesson: {lid}')
    title=lessons[lid]['title']
    group=content['tasks']
    directory=root/'lesson-packs/pc'/lid
    for key,name in [('taskPath','Задание.md'),('solutionPath','Решения.zip')]:
        target=directory/name
        if group[key]!=target.relative_to(root).as_posix() or not target.resolve().is_relative_to(root.resolve()):
            raise ValueError(f'Unexpected worksheet path for {lid}')
    directory.mkdir(parents=True,exist_ok=True)
    task=[f'# {title}']
    answer=[f'# {title}: проверка']
    for exercise in group['exercises']:
        task.extend((f"## {exercise['title']}",exercise['body']))
        answer.extend((f"## {exercise['title']}",exercise['solution']))
    (directory/'Задание.md').write_text('\n\n'.join(task)+'\n','utf-8')
    with ZipFile(directory/'Решения.zip','w') as archive:
        entry=ZipInfo('Решения.md',(2026,12,17,0,0,0))
        entry.compress_type=ZIP_DEFLATED
        archive.writestr(entry,'\n\n'.join(answer)+'\n')
