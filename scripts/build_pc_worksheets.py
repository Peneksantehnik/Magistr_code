"""Generate student and teacher downloads from the checked-in PC worksheet manifest."""
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path('public-content')
PACK = ROOT / 'lesson-packs/pc-worksheets.json'

def paths(lid, key):
    stem = f'lesson-packs/pc/{lid}/'
    return (
        stem + ('Задание.md' if key == 'tasks' else 'Дополнительные задания.md'),
        stem + ('Решения.zip' if key == 'tasks' else 'Дополнительные решения.zip'),
    )

def project_paths(lid, i):
    stem = f'lesson-packs/pc/{lid}/Проект-{i:02d}'
    return stem + '.md', stem + '.zip'

def zip_text(target, contents):
    with ZipFile(target, 'w') as archive:
        for name, body in contents.items():
            entry = ZipInfo(name, (2026, 12, 17, 0, 0, 0))
            entry.compress_type = ZIP_DEFLATED
            archive.writestr(entry, body)

def solution_archive(lid, group, answer):
    result = {'Решения.md': answer}
    if lid not in {'pc-lesson-53','pc-lesson-54'}:
        return result
    for i, exercise in enumerate(group['exercises'],1):
        match = re.search(r'^`{3}python\n(.+?)\n`{3}$',exercise['solution'],re.M|re.S)
        if not match:
            raise ValueError(f'No runnable solution for {lid} item {i}')
        result[f'{i:02d}.py'] = match[1] + '\n'
    return result

def build():
    if not PACK.is_file():
        return
    lessons = {x['id']: x for x in json.loads((ROOT/'data/lessons.json').read_text('utf-8')) if x['courseId']=='pc'}
    for lid, content in json.loads(PACK.read_text('utf-8'))['lessons'].items():
        if lid not in lessons or not re.fullmatch(r'pc-lesson-[0-9]{2}(?:-[0-9])?', lid):
            raise ValueError(f'Unexpected PC lesson: {lid}')
        title=lessons[lid]['title']
        output=ROOT/'lesson-packs/pc'/lid
        output.mkdir(parents=True, exist_ok=True)
        for key in ('tasks','extra'):
            if key not in content:
                continue
            group=content[key]
            task_path, solution_path=paths(lid,key)
            if (group['taskPath'],group['solutionPath'])!=(task_path,solution_path):
                raise ValueError(f'Unexpected worksheet path for {lid}')
            label=group['taskTitle']
            task=[f'# {title}. {label}']
            answer=[f'# {title}. {label}: проверка']
            for exercise in group['exercises']:
                task.extend((f"## {exercise['title']}",exercise['body']))
                answer.extend((f"## {exercise['title']}",exercise['solution']))
            (ROOT/task_path).write_text('\n\n'.join(task)+'\n','utf-8')
            zip_text(ROOT/solution_path, solution_archive(lid,group,'\n\n'.join(answer)+'\n'))
        for i, project in enumerate(content.get('projects',[]),1):
            task_path, project_path = project_paths(lid,i)
            if (project['taskPath'],project['projectPath'])!=(task_path,project_path):
                raise ValueError(f'Unexpected project path for {lid}')
            student=f"# {project['title']}\n\n{project['body']}\n"
            teacher=f"# {project['title']}: эталон\n\n{project['solution']}\n"
            (ROOT/task_path).write_text(student,'utf-8')
            zip_text(ROOT/project_path, {'Задание.md':student,'Эталон.md':teacher})

if __name__ == '__main__':
    build()
