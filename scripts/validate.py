"""Adapted from the educational library v1.1 validator. Never execute uploaded code here."""
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path, PurePosixPath
from practice import outputs
import re
import sys
from zipfile import ZipFile
from xml.etree import ElementTree as ET

if not __debug__:
    sys.exit('Run without Python optimization')
p = Path('public-content')
def read(n):
    return json.loads((p/'data'/f'{n}.json').read_text('utf8'))

def unique(values):
    assert len(values)==len(set(values)), [k for k,v in Counter(values).items() if v>1]

def local(s):
    path = PurePosixPath(s)
    assert not path.is_absolute() and '..' not in path.parts and not re.search(r'[\\:%?#]',s), s
    f = p/path
    assert f.is_file() and f.stat().st_size and f.resolve().is_relative_to(p.resolve()), s
    return f

def link(s):
    assert re.fullmatch(r'https://[a-zA-Z0-9.-]+/[^\s]*',s),s

def check_text(name,data):
    body=data.decode('utf8')
    assert not re.search(r'-----BEGIN [^\n]*PRIVATE KEY|gh[pousr]_[\w]{25,}|github_pat_\w{20,}|sk-[\w-]{25,}|AKIA[A-Z\d]{16}|AIza[\w-]{35}|/workspace/|/home/agent/|(?:password|api_key|access_token)\s*[:=]\s*["\x27][^"\x27]{8,}',body,re.I),name
    if name.endswith('.py'):
        compile(body, name, 'exec')
    if name.endswith('.json'):
        json.loads(body)
    if name.endswith('.svg'):
        for el in ET.fromstring(body).iter():
            assert el.tag.split('}')[-1] not in ('script','foreignObject','iframe','image'),name
            for k,v in el.attrib.items():
                assert not k.lower().startswith('on') and (not k.endswith('href') or v.startswith('#')),name

def forbidden(f):
    return re.search(r'internal-review|integration/|source_register|evidence/|acceptance|magistr-code-.*zip|\.env\b|\.git/|__pycache__|verification\.md|_runs\.json|http_recheck|known_limitations|runtime_checks',str(f),re.I)

courses,lessons,categories,materials=map(read,('courses','lessons','categories','materials'))
for group in (courses,lessons,categories,materials):
    assert group and all(x['title'].strip() and x['id'] for x in group)
    unique([x['id'] for x in group])
unique([c['slug'] for c in courses])
unique([(m['courseId'],m['slug']) for m in materials])
C,L,K=({x['id']:x for x in group} for group in (courses,lessons,categories))
for c in courses:
    assert re.fullmatch('[a-z0-9-]+',c['slug'])
    assert re.fullmatch('#[0-9A-Fa-f]{6}',c.get('accent','#376BA5'))
    if c.get('icon'): local(c['icon'])
for x in lessons+categories:
    assert x['courseId'] in C and isinstance(x['sortOrder'],(int,float))
for category in categories:
    assert category.get('lessonSection','extra') in ('projects','games','extra')
for l in lessons:
    assert l['status'] in ('confirmed','provisional','enrichment')
valid_demo={'external':{'prior-practical-check','prior-practical-route'},
            'pyodide':{'verified-pyodide-console','requires-integration-test'},'local':{'verified-cpython'}}
archives, demos = set(), {}
public={p/'data'/(n+'.json') for n in ('courses','categories','lessons','materials')}
public.update(local(c['icon']) for c in courses if c.get('icon'))
for a in materials:
    cid,k=a['courseId'],a['id']
    assert cid in C and re.fullmatch(r'[a-z][a-z0-9-]*-[0-9]{4}',k) and re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',a['slug']), k
    assert all(a.get(f) for f in ('description','type','prerequisites','tags','audience','lessonIds','categoryIds','preview','demo','license','source')),k
    assert a['description'].strip() and a['earliestLessonId'] in a['lessonIds']
    assert all(L[x]['courseId']==cid for x in a['lessonIds'])
    assert all(K[x]['courseId']==cid for x in a['categoryIds'])
    assert a['difficulty'] in range(1,6) and a['duration']['minutes']>0
    assert a['duration']['bucket'] in ('up-to-5','5-15','15-30','30-60','one-lesson','multi-lesson')
    link(a['source']['url'])
    for path in a.get('solutionPaths',[])+a.get('downloadFiles',[]):
        public.add(local(path))
        if path.endswith('.zip'): archives.add(p/path)
    for field in ('path','mediaLicensePath'):
        if field in a['license']: public.add(local(a['license'][field]))
    pr=a['preview']
    if pr['type']=='text': assert pr['text'].strip()
    else: assert pr['type'] in ('image','audio','video') and local(pr['path']) and pr['alt']
    if 'path' in pr: public.add(local(pr['path']))
    d=a['demo']
    assert d['status'] in valid_demo[d['type']],k
    if d['type']=='external':
        link(d['url'])
        assert not a.get('taskPath') and not a.get('solutionPaths') and a['license']['mode']=='link-only'
        continue
    assert a['origin']=='authored' and a['expectedResult'] and a['solutionPaths'] and a['downloadFiles'],k
    assert a['license']['mode']=='first-party' and local(a['instructionsPath'])
    root=local(a['taskPath']).parent
    assert root==p/'courses'/cid/'materials'/k
    task=local(a['taskPath']).read_text('utf8')
    assert task.startswith('# '+a['title']) and a['taskPath'] not in a['solutionPaths']
    assert all(local(path).parent==root for path in a['solutionPaths']+a['downloadFiles'])
    source=local(d['path'])
    public.update((local(a['taskPath']),local(a['instructionsPath']),source))
    assert source.parent==root
    if d['type']=='pyodide':
        assert d['entryPolicy']=='trusted-catalog-only' and source.name=='demo.py'
        demos[k]=hashlib.sha256(source.read_bytes()).hexdigest()
        for node in ast.walk(ast.parse(source.read_text('utf8'))):
            if isinstance(node,(ast.Import,ast.ImportFrom)):
                modules=[node.module] if isinstance(node,ast.ImportFrom) else [v.name for v in node.names]
                assert set(modules)<={'argparse','csv','io','random','math','graphlib','datetime','dis','unicodedata','html.parser'}
            if isinstance(node,ast.Name):
                assert node.id not in {'exec','eval','open','input','__import__','compile','breakpoint'}
    else:
        assert d['path'] in a['solutionPaths']+a['downloadFiles']
assert set(K)=={x for a in materials for x in a['categoryIds']}
assert archives==set(p.rglob('*.zip'))
assert set(p.rglob('demo.py'))=={local(a['demo']['path']) for a in materials if a['id'] in demos}
for f in p.rglob('*'):
    assert not f.is_symlink() and not forbidden(f),f
    if not f.is_file(): continue
    assert f.suffix in ('.json','.md','.py','.png','.svg','.zip','.gif','.wav','.mp4','.xml','.csv','.txt'), f
    assert f.relative_to(p).parts[0] in ('data','licenses','courses','assets')
    if f.parent==p/'data': assert f.stem in ('courses','categories','lessons','materials')
    if f.suffix=='.zip':
        with ZipFile(f) as z:
            unique(z.namelist())
            assert z.testzip() is None and 'README.md' in z.namelist() and 'solution.py' in z.namelist()
            for name in z.namelist():
                assert not forbidden(name) and PurePosixPath(name).name==name and '\\' not in name
                assert name.endswith(('.py','.json','.md','.txt','.xml','.csv'))
                check_text(name,z.read(name))
                if name!='README.md': public.add(f.with_name(name))
                assert z.read(name)==f.with_name('instructions.md' if name=='README.md' else name).read_bytes(),(f,name)
            for item in f.parent.glob('*'):
                if item.suffix in ('.txt','.csv','.json','.xml'): assert item.name in z.namelist()
    elif f.suffix not in ('.png','.wav','.mp4','.gif'):
        check_text(f.name,f.read_bytes())
        if f.suffix=='.md':
            for url in re.findall(r'\]\(([^)]+)\)',f.read_text('utf8')):
                if not url.startswith(('https://','#')):
                    local(str(f.parent.relative_to(p)/url.split('#')[0]))
unlisted={f for f in p.rglob('*') if f.is_file()}-public
assert not unlisted, f'Files not in public catalog or project downloads: {unlisted}'
approved=json.loads(Path('src/runner/approved.json').read_text())
assert all(demos[k]==v for k,v in approved.items()),'Changed demo requires a new browser test'
py=[m for m in materials if m['courseId']=='python']
assert len(py)>=145 and len(archives)>=45 and sum(bool(m.get('taskPath')) for m in py)>=76
extras=json.loads(Path('src/runner/inputs.json').read_text('utf8'))
for key,(label,example) in extras.items():
    material=next(m for m in materials if m['id']==key)
    assert label and example and material['demo']['type']=='local'
    source=local(material['solutionPaths'][0])
    for node in ast.walk(ast.parse(source.read_text('utf8'))):
        if isinstance(node, ast.Import):
            assert all(item.name=='sys' for item in node.names),key
        if isinstance(node, ast.ImportFrom):
            assert node.module=='calendar',key
        if isinstance(node, ast.Name):
            assert node.id not in {'exec','eval','open','__import__','compile','breakpoint'},key
generated, tasks = outputs()
for name, data in generated.items():
    assert not forbidden(name)
    if not name.endswith('.zip'):
        check_text(name,data)
print(f"OK · {len(tasks)} practice tasks · {len({t['lessonId'] for t in tasks})} practice lessons")
if '--dist' in sys.argv:
    dist=Path('dist')
    for f in dist.rglob('*'):
        assert not forbidden(f) and not f.is_symlink(),f
        if not f.is_file(): continue
        if f.is_relative_to(dist/'practice'):
            assert generated.pop(f.relative_to(dist/'practice').as_posix())==f.read_bytes(),f
            continue
        src=p/f.relative_to(dist)
        if src.exists():
            assert src.read_bytes()==f.read_bytes()
            continue
        assert f.relative_to(dist).parts[0] in ('index.html','app','vendor','.nojekyll'),f
        if f.suffix not in ('.wasm','.woff2','.zip'):
            check_text(f.name,f.read_bytes())
    assert not generated, list(generated)[:5]
    for f in p.rglob('*'):
        if f.is_file(): assert (dist/f.relative_to(p)).is_file()
print(f'OK · {len(materials)} materials · {len(lessons)} lessons · {len(categories)} categories · {len(archives)} projects · {len(approved)}/{len(demos)} approved demos')
