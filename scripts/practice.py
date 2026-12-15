"""Build the public practice index and downloads from the lesson banks. Never run submissions."""
import ast
import hashlib
import io
import json
import re
from collections import Counter
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

LEVELS = ['', 'Простые задачи', 'Средняя сложность', 'Самостоятельное закрепление', 'Для сильных учеников']
GROUPS = {'ordinary': 'Обычная практика', 'strong': 'Практика для сильных учеников'}


def read(path):
    return json.loads(Path(path).read_text('utf8'))


def validate_code(task, lesson):
    code = task['solution']
    tree = ast.parse(code)
    assert code.strip() and code.endswith('\n')
    assert task['mode'] in ('console', 'turtle', 'local')
    if task['mode'] == 'console':
        assert task.get('cases') and not task.get('expected')
        for case in task['cases']:
            assert isinstance(case['input'], str) and case['output']
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                assert all(x.name == 'math' for x in node.names)
            if isinstance(node, ast.ImportFrom):
                assert node.module in ('io', 'html')
            if isinstance(node, ast.Name):
                assert node.id not in ('eval', 'exec', 'open', 'compile', 'globals', 'breakpoint', '__import__')
    else:
        assert task['expected'] and not task.get('cases')
    if lesson['status'] != 'confirmed' or lesson['courseId'] != 'python':
        return
    order = float(lesson['displayNumber'].split('–')[0])
    earliest = {ast.Assign: 2, ast.If: 7, ast.IfExp: 7, ast.BoolOp: 8,
                ast.For: 5 if task['mode']=='turtle' else 12, ast.While: 13,
                ast.FunctionDef: 14, ast.Return: 14, ast.Break: 12, ast.Continue: 12}
    for node in ast.walk(tree):
        assert not isinstance(node, (ast.List, ast.Dict, ast.Set, ast.Tuple, ast.ListComp, ast.DictComp,
                                     ast.SetComp, ast.Subscript, ast.ClassDef, ast.Try, ast.Lambda)), task['id']
        assert order >= earliest.get(type(node), 1), task['id']
        if isinstance(node, ast.Name):
            assert order >= {'input':2,'int':3,'float':3,'len':2,'max':6,'min':6,'abs':6,
                             'math':6,'turtle':5}.get(node.id,1), task['id']


def markdown(t, number):
    body = [f"### {number}. {t['title']}", f"{LEVELS[t['level']]} · {t['minutes']} мин",
            'Нужные знания — ' + ', '.join(t['knowledge']),
            re.sub(r'([\\`*_<>[\]])', r'\\\1', t['statement'])]
    if t['mode'] == 'console':
        case = t['cases'][0]
        if 'input(' in t['solution']:
            body += ['Пример ввода', '```text\n'+case['input']+'\n```']
        body += ['Ожидаемый вывод', '```text\n'+case['output']+'\n```']
    else:
        body += ['Ожидаемый результат', t['expected']]
    return '\n\n'.join(body)+'\n'


def archive(rows):
    data = io.BytesIO()
    with ZipFile(data, 'w') as z:
        for t in rows:
            z.writestr(ZipInfo(t['id']+'.py'), t['solution'].encode(), compress_type=ZIP_DEFLATED)
    return data.getvalue()


def outputs():
    lessons = {v['id']:v for v in read('public-content/data/lessons.json')}
    seen = {v['id'] for v in read('public-content/data/materials.json')}
    titles, solutions, taught = set(), set(), set()
    index, files = [], {}
    for path in sorted(Path('practice').glob('*/*.json')):
        bank = read(path)
        key, rows = bank['lessonId'], bank['tasks']
        lesson = lessons[key]
        assert lesson['courseId'] == bank['courseId'] == path.parent.name
        assert key not in taught and rows
        taught.add(key)
        if lesson['status']=='confirmed' and bank['courseId']=='python':
            counts = Counter(t['level'] for t in rows)
            assert all(counts[level]>=n for level,n in enumerate([5,5,5,10],1)),key
        prefix = bank['courseId']+'/'+path.stem+'/'
        assert re.fullmatch('[a-z0-9-]+/[a-z0-9-]+/', prefix)
        for group, label in GROUPS.items():
            items = [t for t in sorted(rows,key=lambda t:t['level']) if (t['level']==4)==(group=='strong')]
            if not items:
                continue
            heading = f"# {lesson['displayNumber']} · {lesson['title']}"
            if lesson['status']=='provisional':
                heading+=' (предварительная тема)'
            intro = f"{heading}\n\n## {label}\n\n"
            docs = []
            for n,t in enumerate(items,1):
                k = t['id']
                assert re.fullmatch('[a-z][a-z0-9-]+', k) and k not in seen, k
                assert t['title'].strip() and t['statement'].strip() and t['knowledge']
                assert t['level'] in range(1,5) and t['minutes'] > 0
                validate_code(t, lesson)
                name = (bank['courseId'],t['title'].strip().casefold())
                code = ast.dump(ast.parse(t['solution']))
                assert name not in titles and code not in solutions, k
                titles.add(name)
                solutions.add(code)
                seen.add(k)
                doc = markdown(t,n)
                docs.append(doc)
                files[prefix+k+'.md'] = (intro+doc).encode()
                files[prefix+k+'.py'] = t['solution'].encode()
                row = {f:v for f,v in t.items() if f not in ('cases','solution')}
                if 'cases' in t:
                    row.update(expected=t['cases'][0]['output'])
                    if 'input(' in t['solution']:
                        row.update(input=t['cases'][0]['input'])
                row.update(lessonId=key,courseId=bank['courseId'],group=group,number=n,
                           folder='practice/'+prefix,levelName=LEVELS[t['level']])
                index.append(row)
            files[prefix+group+'.md'] = (intro+'\n'.join(docs)).encode()
            files[prefix+group+'.zip'] = archive(items)
    assert all(l['id'] in taught for l in lessons.values()
               if l['courseId']=='python' and l['status']=='confirmed')
    files['index.json'] = json.dumps(index, ensure_ascii=False, separators=(',',':')).encode()
    return files, index


if __name__ == '__main__':
    files, index = outputs()
    for name,data in files.items():
        dest = Path('dist/practice')/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(data)
    candidates = {t['id']:hashlib.sha256(files[t['folder'][9:]+t['id']+'.py']).hexdigest()
                  for t in index if t['mode']=='console'}
    print(json.dumps(candidates))
