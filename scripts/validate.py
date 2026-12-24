"""Adapted from the educational library v1.1 validator. Never execute uploaded code here."""
import ast
from collections import Counter
import hashlib
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import re
import sys
from zipfile import ZipFile
from urllib.parse import unquote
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
for l in lessons:
    assert l['status'] in ('confirmed','provisional','enrichment')
valid_demo={'external':{'prior-practical-check','prior-practical-route'},
            'pyodide':{'verified-pyodide-console','requires-integration-test'},'local':{'verified-cpython'}, 'standalone':{'verified-offline-html'}}
archives, demos = set(), {}
standalone_paths=set()
standalone_labs={'pc-user-0411':'city-budget.html','unity-development-7110':'shader-mask-lab.html','python-0214':'fractal-gallery.html','python-0188':'lunar-threshold.html','design-7701':'component-lab.html','design-7710':'pen-nib-lab.html','unity-development-7104':'checkpoint-lab.html','unity-development-7116':'trigger-lab.html','unity-development-7117':'clue-marble.html','unity-development-7119':'tile-swap.html','python-0215':'router.html','web-development-6112':'contrast-lab.html','web-development-6806':'faq-keyboard.html','unity-development-8125':'satellite-pulse-lab.html','unity-development-7810':'segment-belt.html','game-development-9017':'plaza.html','game-development-7705':'obby.html','game-development-7706':'boost.html','game-development-7707':'segments.html'}
standalone_csp = b'<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src \'unsafe-inline\'; style-src \'unsafe-inline\'; img-src blob:; connect-src \'none\'; base-uri \'none\'; form-action \'none\'">'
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
    assert d['status'] in valid_demo[d['type']] or (cid=='pc-user' and d['type']=='external' and d['status']=='source-reviewed' and a.get('guide') and a.get('restrictions')),k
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
    if d['type']=='standalone':
        assert source.name==standalone_labs.get(k) and d['path'] in a['downloadFiles']
        assert set(d)=={'path','status','type'}
        html=source.read_bytes()
        csp=standalone_csp
        if k=='unity-development-8125':
            csp=b'<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; script-src \'unsafe-inline\';style-src \'unsafe-inline\'; connect-src \'none\'; base-uri \'none\'">'
            assert hashlib.sha256(html).hexdigest()=='ff08a5c549086ac25b4327e530880fd501612125d6b7d11602f0863fcee41050'
        assert len(html)<14000 and html.count(csp)==1
        check_text(source.name,html)
        text=html.replace(csp,b'').replace(b'http://www.w3.org/2000/svg',b'')
        assert text.count(b'<script>')==text.count(b'</script>')==1
        assert not re.search(br'http[s]?://|http-equiv|\burl\s*\(|<(?:iframe|object|embed|link|base)\b|\b(?:fetch|eval|XMLHttpRequest|WebSocket)\s*\(',text,re.I)
        standalone_paths.add(source)
        if k in ('pc-user-0411','game-development-9017','game-development-7705','game-development-7706','game-development-7707'):
            bundle=source.with_name(source.stem+'-offline.zip')
            assert bundle.relative_to(p).as_posix() in a['downloadFiles'] and bundle.stat().st_size<16000
            with ZipFile(bundle) as z:
                assert z.namelist()==[source.name,'task.md','instructions.md'] and z.testzip() is None
                assert all(z.read(n)==(root/n).read_bytes() for n in z.namelist())
            standalone_paths.add(bundle)
        if k=='unity-development-7110':
            bundle=local(d['path']).with_name('shader-mask-offline.zip')
            assert bundle.relative_to(p).as_posix() in a['downloadFiles'] and bundle.stat().st_size<16000
            with ZipFile(bundle) as z:
                assert z.namelist()==[source.name,'instructions.md'] and z.testzip() is None
                assert z.read(source.name)==html and z.read('instructions.md')==(root/'instructions.md').read_bytes()
            standalone_paths.add(bundle)
        if k=='python-0214':
            bundle=local('courses/python/materials/python-0214/fractal-gallery.zip')
            assert bundle.relative_to(p).as_posix() in a['downloadFiles'] and bundle.stat().st_size<16000
            assert hashlib.sha256(bundle.read_bytes()).hexdigest()=='702ecc6c82257f3dd1076c6d068412042e1aa5b8e9f510f7d16dfec21b917741'
            with ZipFile(bundle) as z:
                assert z.namelist()==[source.name,'task.md','instructions.md','starter.py','solution.py','sample-depth4.svg','sample-depth6.svg']
                assert z.testzip() is None and all(z.read(n)==(root/n).read_bytes() for n in z.namelist())
            for name,count in (('sample-depth4.svg',15),('sample-depth6.svg',63)):
                vector=local(a['taskPath']).with_name(name)
                root_svg=ET.parse(vector).getroot()
                assert vector in public and vector.stat().st_size<14000
                assert root_svg.get('viewBox')=='0 0 360 270'
                assert all(n.tag.split('}')[-1] in {'svg','title','rect','line'} for n in root_svg.iter())
                assert len([n for n in root_svg if n.get('class')=='branch'])==count
                assert not any(key.startswith('on') or 'href' in key for node in root_svg.iter() for key in node.attrib)
            standalone_paths.add(bundle)
        if k=='python-0188':
            bundle=local('courses/python/materials/python-0188/lunar-threshold.zip')
            assert bundle.relative_to(p).as_posix() in a['downloadFiles'] and bundle.stat().st_size<16000
            assert hashlib.sha256(bundle.read_bytes()).hexdigest()=='088eec6a44879f884ae7c68049595529e2842431e26041ccf522a3373f45ec24'
            with ZipFile(bundle) as z:
                assert z.namelist()==[source.name,'task.md','instructions.md','starter.py','solution.py']
                assert z.testzip() is None and all(z.read(n)==(root/n).read_bytes() for n in z.namelist())
            standalone_paths.add(bundle)
        if k=='unity-development-7116':
            bundle=source.with_suffix('.zip')
            assert bundle==local('courses/unity-development/materials/unity-development-7116/trigger-lab.zip')
            assert bundle.relative_to(p).as_posix() in a['downloadFiles'] and bundle.stat().st_size<16000
            with ZipFile(bundle) as z:
                assert z.namelist()==[source.name] and z.getinfo(source.name).file_size==len(html)
                assert z.testzip() is None and z.read(source.name)==html
            standalone_paths.add(bundle)
        if k=='web-development-6806':
            bundle=local('courses/web-development/materials/web-development-6806/faq-keyboard-offline.zip')
            assert bundle.relative_to(p).as_posix() in a['downloadFiles'] and bundle.stat().st_size<16000
            with ZipFile(bundle) as z:
                assert z.namelist()==[source.name,'instructions.md'] and z.testzip() is None
                assert z.read(source.name)==html and z.read('instructions.md')==local(a['instructionsPath']).read_bytes()
            standalone_paths.add(bundle)
        if k=='web-development-6112':
            bundle=local('courses/web-development/materials/web-development-6112/contrast-lab-offline.zip')
            assert bundle.relative_to(p).as_posix() in a['downloadFiles'] and bundle.stat().st_size<16000
            assert hashlib.sha256(bundle.read_bytes()).hexdigest()=='0c76f153d3f7e3ce696b7032ced49ac583baeae2300c1a62f6fdd8bcd07a9959'
            with ZipFile(bundle) as z:
                assert z.namelist()==[source.name,'instructions.md']
                assert z.testzip() is None and z.read(source.name)==html
                assert z.read('instructions.md')==local(a['instructionsPath']).read_bytes()
            standalone_paths.add(bundle)
        if k=='unity-development-8125':
            bundle=local('courses/unity-development/materials/unity-development-8125/satellite-pulse-lab-offline.zip')
            assert bundle.relative_to(p).as_posix() in a['downloadFiles'] and bundle.stat().st_size<16000
            assert hashlib.sha256(bundle.read_bytes()).hexdigest()=='a7208f798e7bddf2db3cc7bf1810e3826020dec61e9c6486d873315d1e67d3f8'
            with ZipFile(bundle) as z:
                assert z.namelist()==[source.name,'КАК-ОТКРЫТЬ.md']
                assert z.testzip() is None and z.read(source.name)==html
                assert z.read('КАК-ОТКРЫТЬ.md')==local(a['instructionsPath']).read_bytes()
            standalone_paths.add(bundle)
        if k=='unity-development-7117':
            bundle=local('courses/unity-development/materials/unity-development-7117/clue-marble-offline.zip')
            assert bundle.relative_to(p).as_posix() in a['downloadFiles'] and bundle.stat().st_size<12000
            assert len(a['lessonIds'])==5 and a['source']['url']=='https://learn.unity.com/course/creator-kit-puzzle'
            assert a['origin']=='authored' and a['title']=='Шарик и одна подсказка'
            with ZipFile(bundle) as z:
                assert z.namelist()==[source.name,'task.md','instructions.md']
                assert z.testzip() is None and all(z.read(n)==(root/n).read_bytes() for n in z.namelist())
            standalone_paths.add(bundle)
        if k=='unity-development-7119':
            bundle=local('courses/unity-development/materials/unity-development-7119/tile-swap-offline.zip')
            assert bundle.relative_to(p).as_posix() in a['downloadFiles'] and bundle.stat().st_size<12000
            assert len(a['lessonIds'])==5 and a['source']['url']=='https://unity.com/blog/engine-platform/2d-puzzle-match-3-sample-gem-hunter-match'
            assert a['origin']=='authored' and a['title']=='Три фишки: принять ход или вернуть?'
            with ZipFile(bundle) as z:
                assert z.namelist()==[source.name,'task.md','instructions.md']
                assert z.testzip() is None and all(z.read(n)==(root/n).read_bytes() for n in z.namelist())
            standalone_paths.add(bundle)
        if k=='unity-development-7810':
            bundle=local('courses/unity-development/materials/unity-development-7810/segment-belt-offline.zip')
            assert bundle.relative_to(p).as_posix() in a['downloadFiles'] and bundle.stat().st_size<12000
            assert hashlib.sha256(bundle.read_bytes()).hexdigest()=='35af15894eb13fe1c8a07852cd34a23437d03ac22445c716b79ed77c44a6e000'
            assert a['source']['url']=='https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/builtin-types/arrays'
            expected_members=[source.name,'SegmentBeltStarter.cs','SegmentBeltExample.cs','task.md','instructions.md']
            with ZipFile(bundle) as z:
                assert z.namelist()==expected_members
                assert z.testzip() is None and all(z.read(n)==(root/n).read_bytes() for n in z.namelist())
            for name in ('SegmentBeltStarter.cs','SegmentBeltExample.cs'):
                code=local('courses/unity-development/materials/unity-development-7810/'+name)
                assert code.relative_to(p).as_posix() in a['downloadFiles'] and code.stat().st_size<1600
                data=code.read_bytes()
                check_text(name,data)
                assert b'namespace Magistr.SegmentBelt' in data and b'UnityEngine' not in data
                standalone_paths.add(code)
            standalone_paths.add(bundle)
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
pack_dir=p/'lesson-packs'
pack_archives=set()
pack_counts=Counter()
if pack_dir.exists():
    from import_lesson_pack import md_parts, strip_title
    def pack_file(path, suffix):
        f=local(path)
        assert f.is_relative_to(pack_dir) and f.suffix==suffix, path
        public.add(f)
        return f

    from import_lesson_pack import HTML_FIXTURES

    def plain_fixture(name, data):
        check_text(name,data)
        assert not re.search(r'<\s*(?:script|iframe|object|embed|form|base|img|link|style)\b|\son[a-z]+\s*=|(?:https?:|javascript:|data:|//)',data.decode('utf-8'),re.I),name

    def pack_shell(name,data):
        check_text(name,data)
        lines=data.decode('utf-8-sig').splitlines()
        assert lines[:10]==['#!/usr/bin/env bash','set -eu','export LC_ALL=C','work=$(mktemp -d)',
                            "trap 'rm -rf -- \"$work\"' EXIT",'cd "$work"','git init -q -b main',
                            'git config --local user.name "Student"','git config --local user.email "student@example.invalid"',
                            'git config --local core.autocrlf false'],name
        for line in lines[10:]:
            assert not re.search(r'[|&;]|[<>]',line.replace(' && ','').replace('git merge color; then exit 1; fi','').replace('>','')),line
            assert not re.search(r'(?:https?://|/|\x60|\$\{|\$[^ (])',line),line
            if '>' in line: assert re.search(r'>>? (?:[A-Za-z]+\.(?:txt|tmp|md)|\.gitignore)$',line),line
            assert re.match(r'^(?:git (?:add|commit|status|log|show|diff|restore|switch|merge|revert|rev-list|rev-parse|tag|check-ignore)(?: |$)|(?:printf|echo|test) |true$|rm notes\.txt$|if git merge color; then exit 1; fi$)',line),line
            assert all(re.match(r'^(?:cat [a-z]+\.txt|git (?:status|show|log|rev-list) [\w~.:%= -]+)$',x) for x in re.findall(r'\$\(([^()]+)\)',line)),line

    block6_files=set('a.txt b.txt backup.txt board.txt clean.txt draft.txt help.txt level.txt log.txt long.txt new.txt notes.txt old.txt orders.txt raw.txt readings.txt report.txt scale.txt sessions.txt studio.txt theme.txt unique.txt values.txt'.split())
    block6_labels={'Скачать GIF','Скачать учебные файлы'}

    def pack_media_valid(name,data):
        if name.endswith('.gif'):
            assert data.startswith((b'GIF87a',b'GIF89a')) and len(data)>100 and data.endswith(b';'),name
        else:
            assert name.endswith('.png') and data.startswith(b'\x89PNG\r\n\x1a\n'),name

    def pack6_attachment(name,data):
        basename=PurePosixPath(name).name
        if basename.endswith('.gif'):
            pack_media_valid(basename,data)
        elif basename=='requirements.txt':
            assert data.strip()==b'Pillow>=10',name
        elif basename=='bad.py':
            pack_program(basename,data,sixth=True)
        else:
            assert basename in block6_files|{'Запуск.md'},name
            check_text(name,data)

    block7_adapters={
        'gui.py':'3a19696ec85f4ad9a44a3baa498b44cc7b4cba8d8e2d538ac8dbc4a3f0007354',
        'webapp.py':'fb57948c748ddec578697d4a323f9afbdda985283cc836c333453cd9b3209891',
        'bot_adapter.py':'54455d05dbaa8327e8ac6e6d93e2a740b2a0ca902a1559b0a7d0463edc7cb0ba',
    }
    block7_from={'webapp':{'make_app','serve'},'gui':{'make_window'},'bot_adapter':{'local','telegram'},
        'docx':{'Document'},'openpyxl':{'Workbook','load_workbook'},'openpyxl.styles':{'Font','PatternFill'},
        'openpyxl.utils.exceptions':{'InvalidFileException'},'pathlib':{'Path'},'pypdf':{'PdfReader','PdfWriter'},
        'reportlab.lib.pagesizes':{'A6'},'reportlab.pdfgen':{'canvas'},'zipfile':{'BadZipFile'}}
    block7_methods=set('active add_heading add_page add_page_break add_paragraph add_row add_table advance append argv bind casefold cell cells chdir clear close_app column_dimensions config cos count create_line create_oval create_polygon create_rectangle create_text destroy drawString extract_text fill font game_canvas get index insert isascii isdecimal iter_rows join lower mainloop max_row pages paragraphs parent pi pop read rect remove replace resolve rows rstrip save setFillColorRGB setFont sin sort split splitlines startswith strip style text timer_id title update upper value values width winfo_height winfo_width write Canvas'.split())
    block7_calls=set('Document Font Path PatternFill PdfReader PdfWriter ValueError Workbook abs any enumerate float format int isinstance len load_workbook local make_app make_window max min open print range round serve sorted str sum telegram type'.split())
    def pack7_member(name,data):
        path=PurePosixPath(name)
        assert not path.is_absolute() and '..' not in path.parts and chr(92) not in name
        base=path.name
        if base in block7_adapters:
            check_text(base,data)
            assert hashlib.sha256(data).hexdigest()==block7_adapters[base],name
        elif base=='main.py':
            pack_program(base,data,seventh=True)
        elif path.suffix=='.png':
            pack_media_valid(base,data)
        elif path.suffix=='.pdf':
            assert data.startswith(b'%PDF-') and not re.search(br'/(?:JavaScript|JS|OpenAction|Launch|EmbeddedFile|RichMedia)\b',data),name
        elif path.suffix in ('.docx','.xlsx'):
            with ZipFile(BytesIO(data)) as workbook:
                unique(workbook.namelist())
                assert workbook.testzip() is None and '[Content_Types].xml' in workbook.namelist(),name
                for member in workbook.namelist():
                    inner=PurePosixPath(member)
                    assert not inner.is_absolute() and '..' not in inner.parts
                    assert not re.search(r'vba|externalLink|embeddings|ActiveX',member,re.I),name
                    if member.endswith('.rels'):
                        assert not re.search(br'TargetMode="External"',workbook.read(member),re.I),name
        elif base=='requirements.txt':
            assert set(data.decode('utf-8-sig').split())<={'openpyxl','python-docx','reportlab','pypdf'},name
        elif base=='settings.example.txt':
            check_text(base,data)
            assert [line for line in data.decode().splitlines() if not line.startswith('#') and line.strip()]==['TELEGRAM_BOT_TOKEN=YOUR_TOKEN_FROM_BOTFATHER'],name
        else:
            assert path.suffix in {'.md','.txt'},name
            check_text(base,data)

    block8_methods=set('Button DictReader Draw Error Frame Label Tk add append axhline bar bar_label close configure cos count discard geometry get grid index join legend line mainloop minsize new pack parent radians resolve save savefig scatter set_title set_xlabel set_ylabel set_ylim sin sort split strip subplots tight_layout title update use values write_text writer writerow writerows'.split())
    block8_calls=set('Path ValueError abs all any input int isinstance len list max min open print range round set sorted str sum'.split())
    def pack8_member(name,data):
        path=PurePosixPath(name)
        assert not path.is_absolute() and '..' not in path.parts and chr(92) not in name
        basename=path.name
        if basename in {'main.py','start.py'}:
            pack_program(basename,data,eighth=True)
        elif basename=='requirements.txt':
            assert set(data.decode('utf-8-sig').split()) in ({'Pillow>=10'},{'matplotlib>=3.7'}),name
        elif path.suffix=='.png':
            pack_media_valid(basename,data)
        else:
            assert path.suffix in {'.csv','.md','.txt'},name
            check_text(name,data)

    def pack_program(name, data, third=False, fourth=False, fifth=False, sixth=False, seventh=False, eighth=False):
        check_text(name,data)
        tree=ast.parse(data.decode('utf-8-sig'))
        allowed_turtle={'Turtle','goto','pencolor','penup','pendown','pensize','setup',
                        'speed','bgcolor','hideturtle','done','circle','setheading','forward',
                        'left','right','backward','color'}
        allowed_calls={'int','float','type','input','print','abs','min','max','range','len'}
        definitions={x.name for x in ast.walk(tree) if isinstance(x,ast.FunctionDef) and not x.name.startswith('_')}
        safe_third_attributes={'Screen','Turtle','dot','write','clear','distance','listen','onkey','ondrag','onscreenclick','setx','sety','shape','shapesize','textinput','title','towards','tracer','update','xcor','ycor','find','find_all','text','read'}
        safe_fourth={'Button','Canvas','Entry','Frame','Label','Screen','Tk','Turtle','bgcolor','bind',
                     'clear','color','columnconfigure','config','configure','create_line','create_rectangle',
                     'delete','geometry','get','goto','grid','insert','isdecimal','listen','mainloop','onkey',
                     'pack','pack_propagate','pendown','pensize','penup','pi','setup','sin','speed','title',
                     'tracer','update','write','x','y','Checkbutton','IntVar','LabelFrame','OptionMenu','Scale',
                     'Spinbox','StringVar','grid_propagate','place','rowconfigure','strip'}
        instance_calls={'goto','color','penup','pendown','hideturtle'}
        for node in ast.walk(tree):
            if eighth:
                if isinstance(node,ast.ImportFrom):
                    allow={'PIL':{'Image','ImageDraw'},'pathlib':{'Path'}}
                    assert node.level==0 and set(x.name for x in node.names)<=allow.get(node.module,set()) and all(x.asname is None for x in node.names),name
                elif isinstance(node,ast.Import):
                    assert all((m.name,m.asname) in {('csv',None),('math',None),('matplotlib',None),('matplotlib.pyplot','plt'),('tkinter','tk')} for m in node.names),name
                elif isinstance(node,ast.Attribute):
                    assert node.attr in block8_methods,node.attr
                elif isinstance(node,ast.Call):
                    if isinstance(node.func,ast.Name):
                        assert node.func.id in definitions|block8_calls,node.func.id
                        if node.func.id=='open':
                            assert ast.unparse(node) in {"open(BASE / name, encoding='utf-8', newline='')","open(path, 'w', encoding='utf-8-sig', newline='')"},name
                        if node.func.id=='Path':
                            assert ast.unparse(node)=="Path(__file__)",name
                    else:
                        assert isinstance(node.func,ast.Attribute),name
                        if node.func.attr=='use': assert ast.unparse(node)=="matplotlib.use('Agg')",name
                        if node.func.attr in {'save','savefig','write_text'}:
                            assert ast.unparse(node) in {"im.save(path)","img.save(path)","fig.savefig(BASE / 'weather.png', dpi=130)","fig.savefig(path, dpi=130)","(BASE / 'report.txt').write_text(str(result), encoding='utf-8')"},name
                continue
            if seventh:
                if isinstance(node,ast.ImportFrom):
                    assert node.level==0 and set(x.name for x in node.names)<=block7_from.get(node.module,set()) and all(x.asname is None for x in node.names),name
                elif isinstance(node,ast.Import):
                    assert all((m.name,m.asname) in {('math',None),('os',None),('sys',None)} for m in node.names),name
                elif isinstance(node,ast.Attribute):
                    assert node.attr in block7_methods,node.attr
                elif isinstance(node,ast.Call):
                    if isinstance(node.func,ast.Name):
                        assert node.func.id in definitions|block7_calls,node.func.id
                        if node.func.id=='open':
                            assert len(node.args)==1 and isinstance(node.args[0],ast.Constant) and node.args[0].value in {'correction.txt','participants.txt','values.txt'},name
                            assert len(node.keywords)==1 and node.keywords[0].arg=='encoding' and isinstance(node.keywords[0].value,ast.Constant) and node.keywords[0].value.value=='utf-8',name
                    else:
                        assert isinstance(node.func,ast.Attribute),name
                        if node.func.attr=='chdir': assert ast.unparse(node)=="os.chdir(Path(__file__).resolve().parent)",name
                        if node.func.attr in {'save','write','Canvas'} and node.args:
                            assert isinstance(node.args[0],ast.Constant) and isinstance(node.args[0].value,str) and re.fullmatch(r'[a-z]+\.(?:docx|xlsx|pdf)',node.args[0].value),name
                continue
            if isinstance(node,ast.ImportFrom):
                names=[(x.name,x.asname) for x in node.names]
                assert node.level==0 and ((third and node.module=='bs4' and names==[('BeautifulSoup',None)])
                                          or (sixth and node.module=='PIL' and names==[('Image',None),('ImageDraw',None)])),name
            if isinstance(node,ast.Import):
                assert not fifth and (not sixth or all((m.name,m.asname)==('math',None) for m in node.names)),name
                assert all((m.name,m.asname) in ({('turtle','t'),('math',None),('random',None)}|({('turtle',None)} if third or fourth else set())|({('tkinter','tk')} if fourth else set())) for m in node.names),name
            if isinstance(node,ast.Attribute):
                if sixth:
                    assert node.attr in {'Draw','append','cos','count','ellipse','get','index','isascii','isdecimal','join','line','new','pi','polygon','read','rectangle','remove','rounded_rectangle','save','sin','split','splitlines','strip','text','write'},name
                    continue
                if fifth:
                    assert node.attr in {'append','count','find','insert','lower','pop','remove','replace','sort','strip','upper'},name
                    continue
                if fourth:
                    assert node.attr in safe_fourth,name
                    continue
                if third:
                    assert node.attr in allowed_turtle|safe_third_attributes,name
                    continue
                assert isinstance(node.value,ast.Name),name
                root=node.value.id
                assert (root=='t' and node.attr in allowed_turtle) or (root in ('a','b') and node.attr in instance_calls) or (root,node.attr) in {('math','sqrt'),('math','pi'),('random','randint')},name
            if isinstance(node,ast.Call):
                assert isinstance(node.func,ast.Attribute) or isinstance(node.func,ast.Name) and node.func.id in (allowed_calls|(definitions|{'str','BeautifulSoup','open'} if third else set())|(definitions|{'str','round'} if fourth or fifth else set())|(definitions|{'list','open','round','sorted','str','sum'} if sixth else set())),name
                if isinstance(node.func,ast.Name) and node.func.id=='open':
                    if sixth:
                        assert 1<=len(node.args)<=2 and isinstance(node.args[0],ast.Constant) and node.args[0].value in block6_files,name
                        if len(node.args)==2: assert isinstance(node.args[1],ast.Constant) and node.args[1].value in {'r','w','a'},name
                        if not node.keywords: assert name=='bad.py' and node.args[0].value=='level.txt',name
                    else:
                        assert third and len(node.args)==1 and isinstance(node.args[0],ast.Constant) and node.args[0].value in HTML_FIXTURES,name
                    if sixth and name=='main.py' and ast.unparse(node)=="open('readings.txt', encoding='utf-8', errors='replace')":
                        continue
                    if node.keywords or not sixth:
                        assert len(node.keywords)==1 and node.keywords[0].arg=='encoding' and isinstance(node.keywords[0].value,ast.Constant) and node.keywords[0].value.value=='utf-8',name
                if sixth and isinstance(node.func,ast.Attribute) and node.func.attr=='save':
                    assert len(node.args)==1 and isinstance(node.args[0],ast.Constant) and node.args[0].value=='Результат.gif',name

    def pack_preview(item):
        if 'previewPath' in item:
            suffix=PurePosixPath(item['previewPath']).suffix
            assert suffix in {'.png','.gif'}
            preview=pack_file(item['previewPath'],suffix)
            pack_media_valid(preview.name,preview.read_bytes())
            pack_counts['previews']+=1
            return preview
        return None

    def pack15_window(name, data):
        check_text(name,data)
        tree=ast.parse(data.decode('utf-8-sig'))
        local_functions={node.name for node in ast.walk(tree) if isinstance(node,ast.FunctionDef)}
        widget_methods={'Label','Button','Tk','after','after_cancel','bind','config','geometry','mainloop','pack','title'}
        # The lesson uses a single ordinary window, without OS, file or network capabilities.
        for node in ast.walk(tree):
            assert not isinstance(node,ast.ImportFrom),name
            if isinstance(node,ast.Import):
                assert [(x.name,x.asname) for x in node.names]==[('tkinter','tk')],name
            if isinstance(node,ast.Attribute):
                assert node.attr in widget_methods|{'append'},(name,node.attr)
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name):
                assert node.func.id in local_functions|{'len','range'},name

    for manifest in sorted(pack_dir.glob('*.json')):
        if re.fullmatch(r'pc-\d{2}\.json',manifest.name):
            from pc_pack import validate_pc
            validate_pc(manifest,public,pack_file,check_text,pack_counts,pack_archives)
            continue
        if re.fullmatch(r'design-\d{2}\.json',manifest.name):
            from design_pack import validate_design
            validate_design(manifest,public,pack_file,check_text,pack_counts,pack_archives)
            continue
        if re.fullmatch(r'(?:game|unity)-\d{2}\.json',manifest.name):
            from game_pack import validate_game
            validate_game(manifest,public,pack_file,check_text,pack_counts,pack_archives)
            continue
        if manifest.name=='web-01.json':
            from web_practice import validate_web_practice
            validate_web_practice(manifest,L,public,pack_file,check_text,pack_counts,pack_archives)
            continue
        from web_later import BLOCKS, validate_later_web
        if manifest.stem in BLOCKS:
            validate_later_web(manifest,L,public,pack_file,check_text,pack_counts,pack_archives)
            continue
        third=manifest.name=='block-03.json'
        fourth=manifest.name=='block-04.json'
        fifth=manifest.name=='block-05.json'
        sixth=manifest.name=='block-06.json'
        seventh=manifest.name=='block-07.json'
        eighth=manifest.name=='block-08.json'
        public.add(manifest)
        document=json.loads(manifest.read_text('utf-8'))
        if manifest.name in {'block-09.json','block-10.json'}:
            from late_lesson_packs import validate_document
            validate_document(document,int(manifest.stem.rsplit('-',1)[1]),L,pack_file,pack_preview,pack_archives,pack_counts,check_text,pack_media_valid)
            continue
        assert set(document)=={'lessons'} and document['lessons']
        for lesson_id, lesson_pack in document['lessons'].items():
            assert lesson_id in L and set(lesson_pack)<={'tasks','extra','projects','check'}
            pack_counts['lessons']+=1
            git_lesson=fourth and lesson_id=='python-lesson-18'
            imitation_windows=third and lesson_id=='python-lesson-15'
            if imitation_windows: assert set(lesson_pack)=={'projects'}
            for key in ('tasks','extra'):
                if key not in lesson_pack: continue
                group=lesson_pack[key]
                web=third and lesson_id=='python-lesson-11'
                if fourth:
                    assert isinstance(group.get('intro'),str) and group['intro']
                    assert ('assetsPath' in group)==('assetsLabel' in group)
                    if 'assetsPath' in group:
                        assert group['assetsLabel']=='Скачать изображения'
                        g=pack_file(group['assetsPath'],'.zip')
                        pack_archives.add(g)
                        captures={str(PurePosixPath(e['previewPath']).relative_to(g.parent.relative_to(p))):pack_file(e['previewPath'],'.png').read_bytes() for e in group['exercises'] if 'previewPath' in e}
                        with ZipFile(g) as z:
                            unique(z.namelist())
                            assert z.testzip() is None and set(z.namelist())==set(captures)
                            assert all(z.read(path)==data for path,data in captures.items())
                optional={'intro','assetsPath','assetsLabel'} if fourth or sixth or seventh or eighth else set()
                if eighth:
                    assert ('assetsPath' in group)==('assetsLabel' in group)
                    if 'assetsPath' in group:
                        assert group['assetsLabel']=='Скачать учебные данные'
                        g=pack_file(group['assetsPath'],'.zip')
                        pack_archives.add(g)
                        with ZipFile(g) as z:
                            unique(z.namelist())
                            assert z.testzip() is None
                            for name in z.namelist():
                                path=PurePosixPath(name)
                                assert len(path.parts)==2 and path.parts[0] in {x['title'] for x in group['exercises']},name
                                pack8_member(name,z.read(name))
                if seventh:
                    assert group['assetsLabel']=='Скачать стартовый комплект'
                    g=pack_file(group['assetsPath'],'.zip')
                    pack_archives.add(g)
                    with ZipFile(g) as z:
                        unique(z.namelist())
                        assert z.testzip() is None and 'README урока.md' in z.namelist()
                        for name in z.namelist():
                            path=PurePosixPath(name)
                            if name!='README урока.md': assert len(path.parts)==2 and path.parts[0] in {x['title'] for x in group['exercises']},name
                            pack7_member(name,z.read(name))
                assert set(group)-{'solutionPath'}-optional==({'taskTitle','taskPath','exercises'}|({'assetsPath','intro'} if web else {'intro'} if fifth else set()))
                block6_assets={}
                if sixth:
                    assert ('assetsPath' in group)==('assetsLabel' in group)
                    if 'assetsPath' in group:
                        g=pack_file(group['assetsPath'],'.zip')
                        pack_archives.add(g)
                        assert group['assetsLabel'] in block6_labels
                        with ZipFile(g) as z:
                            unique(z.namelist())
                            assert z.testzip() is None
                            for name in z.namelist():
                                path=PurePosixPath(name)
                                assert not path.is_absolute() and '..' not in path.parts and chr(92) not in name
                                if group['assetsLabel']=='Скачать GIF': assert len(path.parts)==3 and path.parts[:2]==('GIF',group['taskTitle']) and path.suffix=='.gif',name
                                else: assert len(path.parts)==2 and path.parts[0] in {x['title'] for x in group['exercises']},name
                                block6_assets[name]=z.read(name)
                                pack6_attachment(name,block6_assets[name])
                        if group['assetsLabel']=='Скачать GIF':
                            captures={str(PurePosixPath(e['previewPath']).relative_to(g.parent.relative_to(p))):pack_file(e['previewPath'],'.gif').read_bytes() for e in group['exercises']}
                            assert captures==block6_assets
                if web:
                    assets=pack_file(group['assetsPath'],'.zip')
                    pack_archives.add(assets)
                    with ZipFile(assets) as z:
                        unique(z.namelist())
                        assert z.testzip() is None and set(z.namelist())=={f'Учебные HTML/{f}' for f in HTML_FIXTURES}
                        fixtures={f:z.read(f'Учебные HTML/{f}') for f in HTML_FIXTURES}
                        for filename,data in fixtures.items(): plain_fixture(filename,data)
                task=pack_file(group['taskPath'],'.md')
                if web or fifth or sixth or seventh or eighth: assert group['intro']==task.read_text('utf-8-sig').split('\n## 01. ',1)[0].partition('\n')[2].strip()
                assert group['taskTitle'] in {'Практические задания','Дополнительные задания'}
                assert group['exercises'] and [{k:v for k,v in x.items() if k in ('title','body')} for x in group['exercises']]==md_parts(task.read_text('utf-8-sig'))
                for exercise in group['exercises']:
                    assert set(exercise)<={'title','body','solution','previewPath'}|({'solutionLanguage'} if git_lesson else set())
                    pack_preview(exercise)
                pack_counts['exercises']+=len(group['exercises'])
                if 'solutionPath' in group:
                    f=pack_file(group['solutionPath'],'.zip')
                    pack_archives.add(f)
                    with ZipFile(f) as z:
                        unique(z.namelist())
                        ids=[e['title'].split('.',1)[0] for e in group['exercises']]
                        if git_lesson:
                            expected={f'{cid}/{file}' for cid in ids for file in ('Решение.sh','README.md')}
                        elif sixth or seventh or eighth:
                            titles={e['title'] for e in group['exercises']}
                            expected={f'{cid}/{file}' for cid in titles for file in ('main.py','Условие и запуск.md' if seventh else 'Условие.md' if eighth else 'Запуск.md')}
                        else:
                            expected={f'{cid}.py' for cid in ids}
                        extra=set(z.namelist())-expected
                        assert z.testzip() is None and expected<=set(z.namelist())
                        if eighth:
                            for name in z.namelist():
                                path=PurePosixPath(name)
                                assert len(path.parts)==2 and path.parts[0] in titles
                                pack8_member(name,z.read(name))
                        elif seventh:
                            for name in z.namelist():
                                path=PurePosixPath(name)
                                assert len(path.parts)==2 and path.parts[0] in titles
                                pack7_member(name,z.read(name))
                        elif sixth:
                            for name in set(z.namelist())-({f'{cid}/main.py' for cid in titles}):
                                path=PurePosixPath(name)
                                assert not path.is_absolute() and '..' not in path.parts and chr(92) not in name and len(path.parts)==2 and path.parts[0] in titles
                                pack6_attachment(name,z.read(name))
                                if path.name not in {'requirements.txt','Запуск.md'}: assert block6_assets.get(name)==z.read(name),name
                        else:
                            assert extra<=(HTML_FIXTURES|{'Запуск.txt'} if web else set())
                        if web:
                            for filename in extra&HTML_FIXTURES: assert z.read(filename)==fixtures[filename]
                            if 'Запуск.txt' in extra: check_text('Запуск.txt',z.read('Запуск.txt'))
                        for i,exercise in enumerate(group['exercises'],1):
                            cid=ids[i-1]
                            name=f'{cid}/Решение.sh' if git_lesson else exercise['title']+'/main.py' if sixth or seventh or eighth else f'{cid}.py'
                            code=z.read(name)
                            if git_lesson:
                                assert exercise.get('solutionLanguage')=='bash'
                                pack_shell(name,code)
                                check_text('README.md',z.read(f'{cid}/README.md'))
                            else:
                                pack_program(name,code,third,fourth,fifth,sixth,seventh,eighth)
                                if (seventh or eighth) and 'previewPath' in exercise:
                                    result=sorted(x for x in z.namelist() if x.startswith(exercise['title']+'/') and x.endswith('.png'))
                                    assert result and z.read(result[0])==pack_file(exercise['previewPath'],'.png').read_bytes()
                            assert exercise.get('solution')==code.decode('utf-8-sig'), name
                else:
                    assert not any('solution' in x for x in group['exercises'])
            for project in lesson_pack.get('projects',[]):
                assert set(project)-{'previewPath'}-({'starterPath'} if seventh or eighth else set())-({'solutionLanguage'} if git_lesson else set())=={'title','body','taskPath','projectPath','solution'}
                preview=pack_preview(project)
                task=pack_file(project['taskPath'],'.md')
                assert (project['title'],project['body'])==strip_title(task.read_text('utf-8-sig'))
                f=pack_file(project['projectPath'],'.zip')
                pack_archives.add(f)
                pack_counts['projects']+=1
                if seventh or eighth and 'starterPath' in project:
                    starter=pack_file(project['starterPath'],'.zip')
                    pack_archives.add(starter)
                    with ZipFile(starter) as z:
                        unique(z.namelist())
                        assert z.testzip() is None and {'README.md','Задание.md'}<=set(z.namelist())
                        assert z.read('Задание.md')==task.read_bytes()
                        for name in z.namelist():
                            assert PurePosixPath(name).name==name
                            (pack8_member if eighth else pack7_member)(name,z.read(name))
                with ZipFile(f) as z:
                    unique(z.namelist())
                    entry_script='Решение.sh' if git_lesson else 'main.py' if third or fourth or fifth or sixth or seventh or eighth else 'solution.py'
                    members={'Задание.md',entry_script,'README.md'}
                    if third and lesson_id=='python-lesson-11':
                        members.update({'festival.html','requirements.txt'})
                        plain_fixture('festival.html',z.read('festival.html'))
                        assert z.read('requirements.txt').strip()==b'beautifulsoup4'
                    if fourth and 'Зависимости.md' in z.namelist():
                        members.add('Зависимости.md')
                        check_text('Зависимости.md',z.read('Зависимости.md'))
                    if eighth:
                        extras=set(z.namelist())-members
                        assert extras<= {'data.csv','weather.csv','requirements.txt','Результат.png','Пример_report.csv','Пример_report.txt'}
                        for name in extras: pack8_member(name,z.read(name))
                        members.update(extras)
                    if seventh:
                        extras=set(z.namelist())-members
                        assert extras<= {'webapp.py','gui.py','bot_adapter.py','settings.example.txt','Диалог.md','production.xlsx','report.xlsx','report.docx','report.pdf','Результат.png','report_предпросмотр.png','requirements.txt','Вывод.txt'}
                        for name in extras: pack7_member(name,z.read(name))
                        members.update(extras)
                    if sixth:
                        extras=set(z.namelist())-members
                        assert extras<={'Результат.gif','requirements.txt','sessions.txt','readings.txt'},extras
                        for filename in extras: pack6_attachment(filename,z.read(filename))
                        members.update(extras)
                    if preview: members.add(preview.name if sixth or seventh or eighth else 'Результат.png')
                    assert z.testzip() is None and set(z.namelist())==members
                    if preview: assert z.read(preview.name if sixth or seventh or eighth else 'Результат.png')==preview.read_bytes()
                    assert z.read('Задание.md')==task.read_bytes()
                    check_text('README.md',z.read('README.md'))
                    code=z.read(entry_script)
                    if git_lesson:
                        assert project.get('solutionLanguage')=='bash'
                        pack_shell(entry_script,code)
                    elif imitation_windows:
                        pack15_window(entry_script,code)
                    else:
                        pack_program(entry_script,code,third,fourth,fifth,sixth,seventh,eighth)
                    assert project['solution']==code.decode('utf-8-sig')
            if 'check' in lesson_pack:
                check=lesson_pack['check']
                assert set(check)=={'title','body','path'}
                assert (check['title'],check['body'])==strip_title(pack_file(check['path'],'.md').read_text('utf-8-sig'))
direct_books=json.loads(Path('src/lesson-downloads.json').read_text('utf8'))
direct_paths=set(standalone_paths)
for lesson,files in direct_books.items():
    record=L[lesson]
    presentation_lessons={'pc-user-drive-1eGJvLzHgHKshDMFZoFnyEoOmgznIggB2':('pc-04',19),
                          'pc-user-drive-1VLSXM-cy0hyY8Bb6UicXLeSKU87gdkkN':('pc-05',22)}
    if lesson in presentation_lessons:
        from pc_presentation import validate_presentation,validate_presentation_practice
        group,n=presentation_lessons[lesson]
        expected={'project','example','practice','extra'} if n==19 else {'project','example'}
        assert set(files)==expected and record['courseId']=='pc-user' and record['displayNumber']==str(n)
        if n==19:
            for key,suffix in [('practice','practice'),('extra','extras')]:
                path=files[key]
                assert path==f'lesson-packs/{group}/{n}/pc-{n}-{suffix}.pptx'
                f=local(path)
                assert f not in direct_paths
                validate_presentation_practice(f,key,check_text)
                direct_paths.add(f)
        for key,suffix in [('project','starter'),('example','example')]:
            path=files[key]
            assert path==f'lesson-packs/{group}/{n}/pc-{n}-{suffix}.pptx'
            f=local(path)
            assert f not in direct_paths
            validate_presentation(f,n,key=='example',check_text)
            direct_paths.add(f)
        continue
    word_lessons={'pc-user-drive-15--yi4zIdSqTS6K82rMbjVDcuAmHRhye':'17',
                  'pc-user-drive-1LTwgJcFdAn5o81PBJzHbu2Hp0oNfrZJ2':'18'}
    if lesson in word_lessons:
        n=word_lessons[lesson]
        assert record['courseId']=='pc-user' and record['displayNumber']==n
        assert set(files)=={'practice','extra','project','example'}
        for key,path in files.items():
            assert path==f'lesson-packs/pc-04/{n}/word-{n}-{key}.docx'
            f=local(path)
            assert f not in direct_paths and f.stat().st_size<120000
            with ZipFile(f) as z:
                names=z.namelist()
                assert z.testzip() is None and len(names)==len(set(names))
                assert {'[Content_Types].xml','word/document.xml','word/styles.xml','word/numbering.xml'}<=set(names)
                image_paths={'word/media/image1.png','word/media/image2.png'} if n=='18' and key=='example' else set()
                assert {name for name in names if name.startswith('word/media/')}==image_paths
                for name in names:
                    member=PurePosixPath(name)
                    assert not member.is_absolute() and '..' not in member.parts and chr(92) not in name
                    assert not re.search(r'vba|externalLink|embeddings|ActiveX|connections',name,re.I)
                    if name=='docProps/thumbnail.jpeg':
                        assert z.read(name).startswith(bytes.fromhex('ffd8'))
                        continue
                    if name in image_paths:
                        image=z.read(name)
                        assert image.startswith(bytes.fromhex('89504e470d0a1a0a'))
                        assert int.from_bytes(image[16:20],'big')==480 and int.from_bytes(image[20:24],'big')==280
                        continue
                    assert name.endswith(('.xml','.rels')),name
                    data=z.read(name)
                    assert not re.search(br'TargetMode="External"|<w:object|<w:altChunk|<w:instrText',data,re.I),name
                    check_text(name,data)
                tree=ET.fromstring(z.read('word/document.xml'))
                body=' '.join(tree.itertext())
                if n=='17' and key=='project':assert 'транспарт' in body and '8 карточек' in body
                if n=='17' and key=='example':assert 'транспарт' not in body and 'восемь карточек' in body
                if n=='18' and key in ('project','example'):assert 'Последний сигнал' in body
                if image_paths:
                    assert 'Рисунок 2.' in body
                    assert sum(el.tag.endswith('}wrapSquare') for el in tree.iter())==1
                    assert sum(bool(el.get('descr')) for el in tree.iter() if el.tag.endswith('}docPr'))==2
            direct_paths.add(f)
        continue
    assert record['courseId']=='pc-user' and record['displayNumber'] in ('27','28'),lesson
    assert set(files)=={'practice','project','example'},lesson
    n=record['displayNumber']
    for key,suffix in [('practice','practice'),('project','project'),('example','solved')]:
        path=files[key]
        assert path==f'lesson-packs/pc-06/{n}/excel-{n}-{suffix}.xlsx',path
        x=local(path)
        assert x not in direct_paths and x.stat().st_size<120000,path
        with ZipFile(x) as z:
            names=z.namelist()
            assert z.testzip() is None and len(names)==len(set(names)),path
            assert '[Content_Types].xml' in names and 'xl/workbook.xml' in names,path
            for name in names:
                member=PurePosixPath(name)
                assert not member.is_absolute() and '..' not in member.parts and chr(92) not in name
                assert not re.search(r'vba|externalLink|embeddings|ActiveX|connections',name,re.I),name
                assert name.endswith(('.xml','.rels')),name
                body=z.read(name)
                if name.endswith('.rels'):assert not re.search(br'TargetMode="External"',body),name
                check_text(name,body)
        direct_paths.add(x)
# Exact extracts of already validated archives, not an unrestricted public upload route.
from pc_pack import validate_scratch_sample
from web_practice import StaticHtml
from web_later import ExampleHtml
approved_project_extracts={
    'pc-user-drive-1-fzGH2p6-2SSbo_2hWmuQ4XntD733Vkn':('pc-01/01', {'scoreboard-example.txt': 'solution/Паспорт-табло.txt'}),
    'pc-user-drive-1RUbgXfHUNcmKGrb0OuB6dZgtBN-kU4Mt':('pc-01/02', {'propusk.txt': 'solution/propusk.txt'}),
    'pc-user-drive-1fR81eJ92DIAgOQMHj2TgtV0l8HUqhzMU':('pc-01/03', {'station-passport-example.txt': 'solution/Паспорт.txt'}),
    'pc-user-drive-15UkQrLQ0CEbuV0ZsvVwYx3h6NHDCOJC5':('pc-01/04', {'software-choice-example.txt': 'solution/Акт-выбора.txt'}),
    'pc-user-drive-1Ys81gh0PxYUn09d4UhilVVdxjs-lqbi-':('pc-02/07', {'excursion-reference-example.txt': 'solution/Справка.txt'}),
    'pc-user-drive-1qAg4faFQOtYUE3E9ZSnoP43CFWS6s7Lv':('pc-02/10', {'computer-safety-example.txt': 'solution/Памятка.txt'}),
    'pc-user-drive-16wEwo-uJH7oMFI3sAMqKFlUc0kY3QE5R':('pc-02/06', {'table-left-starter.png': 'solution/table-left-starter.png', 'table-right-starter.png': 'solution/table-right-starter.png', 'table-left-example.png': 'solution/table-left-example.png', 'table-right-example.png': 'solution/table-right-example.png'}),
    'pc-user-drive-1kqqB8WGh6rngv7k6UKK9YVVEzPv7QqZ7':('pc-08/36', {'workshop-badge.svg': 'solution/workshop-badge.svg', 'workshop-sketch.svg': 'solution/workshop-sketch.svg', 'workshop-badge.png': 'solution/workshop-badge.png', 'workshop-badge-48.png': 'solution/workshop-badge-48.png'}),
    'pc-user-drive-1Bi0wFOMbfTfcXi6K9sMsYOm7x06m_qhO':('pc-02/08', {'museum-card.txt': 'solution/museum-card.txt', 'museum-edit-log.txt': 'solution/museum-edit-log.txt'}),
    'pc-user-drive-15ycADIAr6EZxKrsmT3xQmYvr7wzlEEMz':('pc-09/41', {'mediatheque-paper-starter.svg': 'solution/mediatheque-paper-starter.svg', 'mediatheque-paper-example.svg': 'solution/mediatheque-paper-example.svg'}),
    'pc-user-drive-1607dJW29fH85h7xd0YJMwZdSdrBOoreX':('pc-10/50', {'museum-floor-starter.pdf': 'solution/museum-floor-starter.pdf', 'museum-floor-example.pdf': 'solution/museum-floor-example.pdf'}),
    'pc-user-drive-1S1pqzoLhdbo63Jv-AEmlXIYtZ6A3mRo3':('pc-10/49', {'floating-islands-plan.svg': 'solution/floating-islands-plan.svg', 'floating-islands-profile.svg': 'solution/floating-islands-profile.svg'}),
    'pc-user-drive-1gPkSt7GsDpKm9NX2AZ9kFjU7l8lBs3IA':('pc-09/43', {'exhibit-card-starter.svg': 'solution/exhibit-card-starter.svg', 'lunar-card.svg': 'solution/lunar-card.svg', 'mirror-card.svg': 'solution/mirror-card.svg', 'satellite-card.svg': 'solution/satellite-card.svg'}),
    'pc-user-drive-1kvcsdiZ7es3O5D84SgazsR54zHlDe1_r':('pc-09/44', {'museum-poster-starter.html': 'solution/museum-poster-starter.html', 'museum-poster.html': 'solution/museum-poster.html'}),
    'pc-user-drive-1pexUQdk1IYmcAYm1LxbRHz2oatcDawuW':('pc-12/57', {'museum-guide.html': 'solution/museum-guide.html'}),
    'game-development-drive-19h4yaRazftSRhhUGKV9iTHKZClmgQ6mG':('game-04/18', {'game-18-grid-lab.html': 'solution/game-18-grid-lab.html'}),
    'game-development-drive-1xpxg3y_JIsEMQX7c_WyeaXKbU3IpyAB8':('game-04/19', {'game-19-grid-lab.html': 'solution/game-19-grid-lab.html'}),
    'game-development-drive-1YYmb_Qh8m2uwDrLbBEEQx7znaYEp2zLo':('game-04/20', {'game-20-grid-lab.html': 'solution/game-20-grid-lab.html'}),
    'game-development-drive-1crgapI6dg4StIpAWhaQe1qdlENydd05l':('game-08/36', {'run-summary-starter.svg': 'solution/run-summary-starter.svg', 'run-summary-example.svg': 'solution/run-summary-example.svg'}),
    'game-development-drive-1j4TgC_NYI_uucdxjf_6XWofpCktpR61s':('game-08/37', {'shape-classifier-starter.svg': 'solution/shape-classifier-starter.svg', 'shape-classifier-example.svg': 'solution/shape-classifier-example.svg'}),
    'game-development-drive-1pX5Y6uWuMvEwFWtDD3iM38IpcY_OMbBV':('game-08/38', {'lamp-return-starter.svg': 'solution/lamp-return-starter.svg', 'lamp-return-example.svg': 'solution/lamp-return-example.svg'}),
    'game-development-drive-1qfgMtPxpGRfdOoNnjDR1lOaVBTlgJ8GA':('game-07/32', {'postal-grid-starter.svg': 'solution/postal-grid-starter.svg', 'postal-grid-example.svg': 'solution/postal-grid-example.svg'}),
    'game-development-drive-1b1SY8ZhAVeKLZ9CvZRxpgeNEMH3GbY9B':('game-07/33', {'token-trace-starter.svg': 'solution/token-trace-starter.svg', 'token-trace-example.svg': 'solution/token-trace-example.svg'}),
    'game-development-drive-1i5XSHc3x1NGfpkOhN48ovgRTT9XllCoG':('game-07/34', {'beacon-loop-starter.svg': 'solution/beacon-loop-starter.svg', 'beacon-loop-example.svg': 'solution/beacon-loop-example.svg'}),
    'game-development-drive-1TS2KZ5OjoMyJRNjt7-N_wraJZ98_8ysE':('game-07/35', {'entry-logic-starter.svg': 'solution/entry-logic-starter.svg', 'entry-logic-example.svg': 'solution/entry-logic-example.svg'}),
    'game-development-drive-1dpVK6oCds7apbHPE0b0eU6r83BNGea23':('game-05/25', {'gamelab.zip': 'solution/gamelab.zip'}),
    'game-development-drive-1HLC605U8WrLbT-MiQQcVO2FwoYEZG8eQ':('game-06/26', {'gate-test-draft.docx': 'solution/gate-test-draft.docx', 'gate-test-example.docx': 'solution/gate-test-example.docx'}),
    'game-development-drive-1AbxDn3reM33l7pUpTDjiiYDyov5ycFZ8':('game-06/27', {'night-station-starter.pptx': 'solution/night-station-starter.pptx', 'night-station-example.pptx': 'solution/night-station-example.pptx', 'night-station-reveal.html': 'solution/night-station-reveal.html'}),
    'game-development-drive-1w4YoRxfOSm0sbaVWbF6oEkoUQ-3tf5nS':('game-06/28', {'courier-passport-starter.docx': 'solution/courier-passport-starter.docx', 'courier-passport-example.docx': 'solution/courier-passport-example.docx'}),
    'game-development-drive-1UsvvZplhpTValnsJoZWukSQmY-_HxQ6S':('game-02/07', {'wind-map-starter.svg': 'solution/wind-map-starter.svg', 'wind-map-example.svg': 'solution/wind-map-example.svg'}),
    'game-development-drive-1UXkIVub3fohpZGduA2f4Ro968IS9tU2L':('game-02/10', {'guide-search-starter.svg': 'solution/guide-search-starter.svg', 'guide-search-example.svg': 'solution/guide-search-example.svg'}),
    'game-development-drive-18Z5mwPSKrtGn_J7Bfi7YIpz5uwh7Pn9C':('game-03/11', {'mod-safety-starter.svg': 'solution/mod-safety-starter.svg', 'mod-safety-example.svg': 'solution/mod-safety-example.svg'}),
    'game-development-drive-1jrIBMFFpmiX16hMQzkyFWdWS-B-D6ivs':('game-03/12', {'relay-signals-starter.svg': 'solution/relay-signals-starter.svg', 'relay-signals-example.svg': 'solution/relay-signals-example.svg'}),
    'game-development-drive-107MsrukQ46Ug_whTdSb-rTL8eHfL3FyD':('game-13/64', {'table-score-starter.svg': 'solution/table-score-starter.svg', 'table-score-example.svg': 'solution/table-score-example.svg'}),
    'game-development-drive-1qnYyqDp5ewV1HiYwQlhVElyYQvIJEpl9':('game-13/65', {'expedition-tokens-starter.svg': 'solution/expedition-tokens-starter.svg', 'expedition-tokens-example.svg': 'solution/expedition-tokens-example.svg'}),
    'game-development-drive-1SD_vj7M4vYDu3g-SlKOk_l08G3TyB3_a':('game-14/66', {'library-grid-starter.svg': 'solution/library-grid-starter.svg', 'library-grid-example.svg': 'solution/library-grid-example.svg'}),
    'game-development-drive-1zVvyPnA6sNhgBeU8mMZ9ksn4cVzLjis4':('game-14/67', {'gate-logic-starter.svg': 'solution/gate-logic-starter.svg', 'gate-logic-example.svg': 'solution/gate-logic-example.svg'}),
    'game-development-drive-1OW-xUn7GeGSvw24J-gXPzHZbCsgH1CZ-':('game-12/59', {'archive-plan-starter.svg': 'solution/archive-plan-starter.svg', 'archive-plan-example.svg': 'solution/archive-plan-example.svg'}),
    'game-development-drive-1LDCrV7Kmf3ecMMyjB_S2dLqkBtSvxa5m':('game-12/60', {'archive-gray-example.rbxlx': 'solution/archive-gray-example.rbxlx', 'archive-gray-starter.rbxlx': 'solution/archive-gray-starter.rbxlx'}),
    'game-development-drive-1JP0VH4eXB5CArW1LCx1n9nV2GVnI2xmA':('game-13/61', {'archive-ui-example.rbxlx': 'solution/archive-ui-example.rbxlx', 'archive-ui-starter.rbxlx': 'solution/archive-ui-starter.rbxlx'}),
    'game-development-drive-1BvXxtWCe_5RV3r6rsMyoVsht3Ea9Qtjn':('game-13/62', {'archive-test-template.csv': 'solution/archive-test-template.csv'}),
    'game-development-drive-1dPOTBadk17JpREdZwFAOK4Bnah5lssri':('game-13/63', {'archive-final.rbxlx': 'solution/archive-final.rbxlx', 'archive-frame-1.svg': 'solution/archive-frame-1.svg', 'archive-frame-2.svg': 'solution/archive-frame-2.svg', 'archive-frame-3.svg': 'solution/archive-frame-3.svg'}),
    'game-development-drive-1sRHaygfygCxqDZnc9uaJCPdq8zKVODRS':('game-11/54',{'beacons-route-starter.rbxlx': 'solution/beacons-route-starter.rbxlx', 'beacons-route-example.rbxlx': 'solution/beacons-route-example.rbxlx', 'beacons-paths.svg': 'solution/beacons-paths.svg'}),
    'game-development-drive-128v9QMQZehzmoqQIkNj1uNuuAEk-2x9O':('game-11/55',{'beacons-round-starter.rbxlx': 'solution/beacons-round-starter.rbxlx', 'beacons-round-example.rbxlx': 'solution/beacons-round-example.rbxlx'}),
    'game-development-drive-1CjY2QbmHvN5YThga6X9bY2e7nr59yVa4':('game-12/56',{'exhibition-icons-starter.svg': 'solution/exhibition-icons-starter.svg', 'exhibition-icons-example.svg': 'solution/exhibition-icons-example.svg', 'exhibition-icons-preview.png': 'solution/exhibition-icons-preview.png'}),
    'game-development-drive-17FWL5eIESfGnjf2QhZCWsZgMNSO7lXK_':('game-12/57',{'greenhouse-v1-starter.rbxlx': 'solution/greenhouse-v1-starter.rbxlx', 'greenhouse-v1-example.rbxlx': 'solution/greenhouse-v1-example.rbxlx'}),
    'game-development-drive-18OcFmjS3EAJqQhxW-n_ofqqZFhe7e6Eq':('game-12/58',{'greenhouse-v2-starter.rbxlx': 'solution/greenhouse-v2-starter.rbxlx', 'greenhouse-v2-example.rbxlx': 'solution/greenhouse-v2-example.rbxlx', 'greenhouse-v1-comparison.rbxlx': 'solution/greenhouse-v1-comparison.rbxlx'}),
    'pc-user-drive-1BhqI_xH259g9a9aRBptcF1W-8tYnxPtK':('pc-04/20',{'exhibit-starter.pptx': 'solution/exhibit-starter.pptx', 'exhibit-example.pptx': 'solution/exhibit-example.pptx', 'exhibit-rubric-starter.docx': 'solution/exhibit-rubric-starter.docx', 'exhibit-rubric-example.docx': 'solution/exhibit-rubric-example.docx'}),
    'pc-user-drive-1JrVcNyFIbqPM6rWMKXx3MQz46Gtx25IH':('pc-05/23',{'courier-board-starter.svg': 'solution/courier-board-starter.svg', 'courier-board-example.svg': 'solution/courier-board-example.svg', 'courier-trace-starter.txt': 'solution/courier-trace-starter.txt', 'courier-trace-example.txt': 'solution/courier-trace-example.txt'}),
    'web-development-lesson-20':('web-04/20',{'git-lab.sh':'git-lab.sh'}),
    'pc-user-drive-1MmKt0m_RT7G1fCvkHGC0uVMOwVkv80ZK':('pc-03/15',{'state-code-starter.txt': 'solution/state-code-starter.txt', 'state-code-example.txt': 'solution/state-code-example.txt'}),
    'pc-user-drive-1HtAoehS8gg-XUBU5Q0jK7jrfTmwSA6p7':('pc-04/16',{'museum-cards-starter.txt': 'solution/museum-cards-starter.txt', 'bridge-starter.png': 'solution/bridge-starter.png', 'lighthouse-starter.png': 'solution/lighthouse-starter.png', 'bridge.png': 'solution/ready/bridge.png', 'lighthouse.png': 'solution/ready/lighthouse.png', 'museum-order.txt': 'solution/ready/museum-order.txt'}),
    'pc-user-drive-1VBxZL4tO1UOJ4aItB-y4p7EOyyQ2ID1m':('pc-05/24',{'archive-route-starter.txt': 'solution/archive-route-starter.txt', 'archive-grid.svg': 'solution/archive-grid.svg', 'archive-route-example.txt': 'solution/archive-route-example.txt'}),
    'pc-user-drive-1C5DcG97SWwGdeRCPHvXslFA3wl3U7hnL':('pc-06/26',{'handoff-plan-starter.txt': 'solution/handoff-plan-starter.txt', 'handoff-example.txt': 'solution/handoff-example.txt'}),
    'game-development-drive-19mDndCrrEuoqCK9NI20Co61ypl1_Phbh':('game-10/49',{'dock-trail-starter.rbxlx': 'solution/dock-trail-starter.rbxlx', 'dock-trail-example.rbxlx': 'solution/dock-trail-example.rbxlx'}),
    'game-development-drive-1sq0_OHzq0vFLu3fP1eaEZVZVEPUUpBCg':('game-10/50',{'gallery-guide-starter.rbxlx': 'solution/gallery-guide-starter.rbxlx', 'gallery-guide-example.rbxlx': 'solution/gallery-guide-example.rbxlx'}),
    'game-development-drive-1e-FCqndM4BUVJzjc7WTZnNzCoCTl6e-b':('game-11/51',{'model-scan-starter.rbxlx': 'solution/model-scan-starter.rbxlx', 'model-scan-example.rbxlx': 'solution/model-scan-example.rbxlx'}),
    'game-development-drive-1PuccKQ26285SBpG7zbpIiEQHS-d5d3PE':('game-11/52',{'schedule-board-starter.rbxlx': 'solution/schedule-board-starter.rbxlx', 'schedule-board-example.rbxlx': 'solution/schedule-board-example.rbxlx'}),
    'game-development-drive-1TFBiyyH4l-T-UVx8KXqXkFfQzB5XMs6J':('game-11/53',{'cards-example.mp4': 'solution/cards-example.mp4', 'card-a.png': 'solution/assets/A.png', 'card-b.png': 'solution/assets/B.png', 'card-c.png': 'solution/assets/C.png'}),
    'design-drive-1XNBOxWbbsbAfPRYOkjh5hcPQPuCE-tSN':('design-04/16',{k:'solution/'+k for k in ('museum-retouch-starter.psd', 'museum-retouch-example.psd', 'retouch-before.png', 'retouch-after.png', 'retouch-interventions.csv')}),
    'design-drive-12aaCeUblywO5BErn8Cr5DQWFligu9B51':('design-04/18',{k:'solution/'+k for k in ('museum-icons-starter.svg', 'museum-icons-example.svg', 'museum-icons-preview.png')}),
    'design-drive-1ynuAui9FjMwzn1wYeKRXtfmImTN_CG1u':('design-04/20',{k:'solution/'+k for k in ('workshop-stickers-starter.svg', 'workshop-stickers-editable.svg', 'workshop-stickers-sheet.png', 'workshop-done.png', 'workshop-pause.png', 'workshop-help.png', 'workshop-detail.png')}),
    'pc-user-drive-197C46ltESJa4dxtvcZ50BwtOOc28nIuM':('pc-06/29',{'storage-plan-starter.svg': 'solution/storage-plan-starter.svg', 'storage-plan-example.svg': 'solution/storage-plan-example.svg', 'storage-checklist-starter.txt': 'solution/storage-checklist-starter.txt', 'storage-checklist-example.txt': 'solution/storage-checklist-example.txt'}),
    'pc-user-drive-1lJepovW2P40poTvrdiTY1wFRiqWVpGty':('pc-06/30',{'park-plan-starter.svg': 'solution/park-plan-starter.svg', 'park-plan-example.svg': 'solution/park-plan-example.svg', 'park-budget-starter.txt': 'solution/park-budget-starter.txt', 'park-budget-example.txt': 'solution/park-budget-example.txt'}),
    'pc-user-drive-17Xu7FYfb691bEN5Rx4-SqhAiRO01RsoQ':('pc-11/55',{'catalog-starter.xlsx': 'solution/catalog-starter.xlsx', 'catalog-example.xlsx': 'solution/catalog-example.xlsx'}),
    'game-development-drive-1Hhn4WV5V0L-TEYCWFpjLmpgzrD7ZAa7_':('game-09/43',{k:'solution/'+k for k in ('route-marker.stl', 'route-marker.scad', 'marker-projections.svg', 'marker-blank.svg')}),
    'game-development-drive-1Ne7q-iO1nDuazhVnm4PIWc0yCHnXBzod':('game-10/46',{k:'solution/'+k for k in ('archive-night-starter.rbxlx', 'archive-night-example.rbxlx', 'archive-score.server.luau')}),
    'game-development-drive-1m_0nmo5uaDZawr8a8cMp-LmgAMmjCdqx':('game-10/47',{k:'solution/'+k for k in ('puzzle-night-square.png', 'puzzle-night-portrait.png', 'puzzle-night-square.svg', 'puzzle-night-portrait.svg')}),
    'game-development-drive-11ed87PIDJiu5RaxkfA_MethlHHwqgHxS':('game-10/48',{k:'solution/'+k for k in ('courier-run-starter.rbxlx', 'courier-run-example.rbxlx', 'courier-boost.server.luau')}),
    'pc-user-drive-1ghAfDM8XL80Ah13uekLdvp5-3Y8eZuhq':('pc-03/11',{k:"solution/"+k for k in ('station-base.vox', 'station-sign.vox', 'station-views.png')}),
    'pc-user-drive-1A-ZAmNQsoaTEdVj2VPUScyTBApegEwdz':('pc-03/12',{k:"solution/"+k for k in ('kiosk-v1.vox', 'kiosk-v2.vox', 'kiosk-before-after.png')}),
    'pc-user-drive-1bpOK-SZr9Stqj-1PiaAfCeETTc3u-bHU':('pc-03/13',{k:"solution/"+k for k in ('postal-starter.sb3', 'postal-station.sb3')}),
    'pc-user-drive-1NTC_6aVSRfcLFgvC1s8NvX2PKbZiBmFE':('pc-03/14',{k:"solution/"+k for k in ('pixel-signal-starter.sb3', 'pixel-signal.sb3', 'signal-1.png', 'signal-2.png', 'signal-3.png')}),
    'design-drive-1zfbOPCdd4tXLE2ihQKIz92uKmoYnpycS':('design-03/11',{k:'solution/'+k for k in ('paper-navigator-starter.pptx', 'paper-navigator-example.pptx')}),
    'design-drive-1XSNGRf2uAwpw0w4bulWv3XRsS0DznmTj':('design-03/12',{k:'solution/'+k for k in ('sort-animation-starter.pptx', 'sort-animation-example.pptx')}),
    'design-drive-1Yd_RQgEuChCSxT3UB_ElltiE1NCrLOLL':('design-03/13',{k:'solution/'+k for k in ('exhibit-report-starter.pptx', 'exhibit-report-example.pptx')}),
    'pc-user-drive-1GaV-grcaOngoIoDvuqHSP-xcfwXTlRHf':('pc-05/21',{k:"solution/"+k for k in ('class-signs-starter.svg', 'class-signs-example.svg', 'class-signs-example.png')}),
    'pc-user-drive-1HucLvHM4fAsty1VCUSKhSva1wNQT7efW':('pc-11/51',{k:"solution/"+k for k in ('book-exchange-starter.blend', 'book-exchange-example.blend', 'book-exchange-front.svg', 'book-exchange-top.svg')}),
    'pc-user-drive-1tMlj2xrLCCqRdGzgCMk7RAwbrkToBEQW':('pc-11/52',{k:"solution/"+k for k in ('mini-station-starter.blend', 'mini-station-example.blend', 'mini-station.png')}),
    'game-development-drive-17NZdsJYokk2B8fXbjCLl3cJYglhJOGY5':('game-08/39',{k:'solution/'+k for k in ('entry-station-starter.rbxlx', 'entry-station-example.rbxlx', 'entry-station-plan.svg')}),
    'game-development-drive-1miqB9yyMT8UMSfiduwb2godRrI15my5W':('game-08/40',{k:'solution/'+k for k in ('gap-bridge-starter.rbxlx', 'gap-bridge-example.rbxlx', 'gap-bridge-plan.svg')}),
    'game-development-drive-1iUaeItJpyXcnkHqOcx6YhuJRDXFIMTMY':('game-09/41',{k:'solution/'+k for k in ('station-sensor-starter.rbxlx', 'station-sensor-example.rbxlx', 'station-sensor-plan.svg')}),
    'game-development-drive-1vI288_B3h7mRRJjKRxYGrRibaZSeU0Vt':('game-09/42',{k:'solution/'+k for k in ('ravine-plan.svg', 'ravine-terrain.luau')}),
    'design-drive-1lQzM5HoXsP1HbJ_ss9403JrLMrYDmwTO':('design-03/14',{k:'solution/'+k for k in ('exhibit-badges-starter.psd', 'exhibit-badges.psd')}),
    'design-drive-1i4DlPex-eeN73pxzTcrVC9Z7e8ijNK4z':('design-03/15',{k:'solution/'+k for k in ('day-night-starter.psd', 'day-night.psd')}),
    'design-drive-17fG2-NCNHmV7ugnhwIpDYAoeYncHHiQJ':('design-04/17',{k:'solution/'+k for k in ('beacon-starter.psd', 'beacon-frames.psd', 'beacon-loop.gif')}),
    'game-development-drive-15ynYnDBDW5NJUp4BZCO8CDbyzWddjR-2':('game-06/29',{k:'solution/'+k for k in ('station-check.csv', 'station.html')}),
    'game-development-drive-1fqDTLMELrvIoPwU-zWLVKlExn-Kc0GMS':('game-06/30',{k:'solution/'+k for k in ('playtest-journal.csv', 'museum-gate.html')}),
    'game-development-drive-1_CHjK7MRiQyVZanLI4gBU3MMfSRkCJTU':('game-07/31',{k:'solution/'+k for k in ('show-run.csv', 'storyboard.svg', 'delivery.html')}),
    'pc-user-drive-1prjXu9LOb9nWOtxqrXroIU4wdvtzItAH':('pc-07/34',{n:'solution/'+n for n in ('window-starter.psd', 'window-starter.xcf', 'window-example.xcf', 'window-open.png', 'window-closed.png', 'window-object.png')}),
    'pc-user-drive-1COcJC-76C1k-q4ljezNE0VA2SjlTpalf':('pc-07/35',{n:'solution/'+n for n in ('lighthouse-frames.psd', 'lighthouse.xcf', 'lighthouse.gif', 'lighthouse-timing.csv')}),
    'web-development-lesson-2':('web-01/2',{'museum-card.html':'index.html'}),
    'pc-user-drive-1FWzs7r7urYNG7HXTkfJl4ORDUkaleuj1':('pc-07/33',{n:'solution/'+n for n in ('paper-bird-starter.psd', 'paper-bird-starter.xcf', 'paper-bird-example.xcf', 'paper-bird-1430.png', 'paper-bird-1500.png')}),
    'web-development-lesson-4':('web-01/4',{'film-crew-checklist.html':'index.html'}),
    'web-development-lesson-12':('web-03/12',{'board-game-library.html':'index.html'}),
    'web-development-lesson-17':('web-04/17',{'field-recording-checklist.html':'index.html'}),
    'web-development-lesson-22':('web-05/22',{'paper-theatre.html':'index.html'}),
    'design-drive-1Cl2eSAvn50gk-sQPzo91fCVEVt5OmFse':('design-01/01',{f'{name}.svg':f'solution/{name}.svg' for name in ('books','cables','notes')}),
    'design-drive-1Dy-1GBmRfDHekV5DZ7eISTBdMPHGfX68':('design-01/02',{n:'solution/'+n for n in ('museum-starter.svg', 'museum-open.svg', 'museum-closed.svg')}),
    'design-drive-1dshDxJH-FJmtu_0FpGRPu7enYgPefr9w':('design-01/03',{n:'solution/'+n for n in ('route-starter.svg', 'route-first.svg', 'platform-first.svg')}),
    'design-drive-1i0p493Fb1Q28KsUHgEAdJE11Jz4KehZk':('design-01/04',{n:'solution/'+n for n in ('workshop-starter.svg', 'workshop-example.svg')}),
    'design-drive-1yieCuyZm1f6tTr2R2Xr4VWqJ0upzR2ZV':('design-01/05',{n:'solution/'+n for n in ('fair-starter.svg', 'fair-example.svg')}),
    'design-drive-1lkyvbbkzZjmvUq11q1Fce6YHQVroB5fx':('design-02/06',{n:'solution/'+n for n in ('palette-starter.svg','palette-example.svg')}),
    'design-drive-1_c5Ra2kc-thkgcfNvZPSQ6HNK3-lsZ3_':('design-02/07',{n:'solution/'+n for n in ('orbit-starter.svg', 'orbit-example.svg', 'orbit-example.png')}),
    'design-drive-1r4PcNBPKVF9vosVVoBNQc0PdN0RCQfdQ':('design-02/09',{n:'solution/'+n for n in ('honeycomb-card-starter.svg', 'honeycomb-card-examples.svg', 'honeycomb-card-preview.png')}),
    'design-drive-1jJ217Uopr7zhTKuTDZ8tq3Uir98IerwX':('design-02/10',{n:'solution/'+n for n in ('forms-sketches.svg', 'forms-poster-example.svg', 'forms-poster-example.png', 'forms-decision-log.txt')}),
    'design-drive-1Fh0Uc6H5F-It-bBZRjxWWmoShkJS0kP8':('design-02/08',{n:'solution/'+n for n in ('cassette-poster-starter.svg', 'cassette-poster-sketches.svg', 'cassette-poster-example.svg', 'cassette-poster-example.png')}),
    'design-drive-13cqQgqnPMVnnMksLVLm4V5vT5r3huU6w':('design-04/19',{n:'solution/'+n for n in ('maple-book-starter.svg', 'maple-versions.svg', 'maple-avatar.png')}),
    'design-drive-1ksFv24wtkl2KM0s_fsnFLn6lhehuEmhM':('design-05/25',{n:'solution/'+n for n in ('switch-panel-starter.blend', 'switch-panel-example.blend')}),
    'design-drive-1mqm7rOhxIs3e4xhgf7a4EBrqzp7TrX6u':('design-05/22',{n:'solution/'+n for n in ('signal-base.vox', 'signal-stop.vox', 'signal-go.vox')}),
    'design-drive-1hSZtmNENsxfpwtkmAwF9MyYv0CBq3kQh':('design-05/23',{n:'solution/'+n for n in ('label-base.vox', 'label-relief.vox', 'label-relief.stl', 'label-sections.png')}),
    'design-drive-1RqLOpuY69K-kbViEuCvZlS9ZXdHP3ecO':('design-06/28',{k:'solution/'+k for k in ('radio-starter.svg', 'radio-example.svg', 'radio-preview.html')}),
    'design-drive-1sb4nlS5QZIayWJ-zcx82T5Lo9YtZNcK4':('design-06/29',{k:'solution/'+k for k in ('quiet-map-grid.svg', 'quiet-map.svg')}),
    'design-drive-14_b80hFEZfBaH93Lrne0DH-3LwnnhpbA':('design-06/30',{k:'solution/'+k for k in ('quiet-960-starter.svg', 'quiet-360-starter.svg', 'quiet-960-example.svg', 'quiet-360-example.svg', 'quiet-preview.html')}),
    'design-drive-1MLXVYcQoaCqgaSei2g5uyxMFytoInC09':('design-07/31',{k:'solution/'+k for k in ('passport-starter.svg', 'passport-example.svg')}),
    'design-drive-1mpFMb2foiYs5o1tq3odBQc6p7SgnDPZo':('design-07/32',{k:'solution/'+k for k in ('board-starter.svg', 'board-example.svg')}),
    'design-drive-12GI5renLih3KEL56eXuMuVqGAnfSzZOn':('design-07/33',{k:'solution/'+k for k in ('mark-grid.svg', 'mark.svg', 'mark-horizontal.svg', 'mark-inverse.svg', 'mark-size-check.png')}),
    'design-drive-1PAeRFwx80gdHli5qZ_cmwoTLk7ovPFsr':('design-07/34',{k:'solution/'+k for k in ('touchpoint-starter.svg', 'touchpoint-plan.svg', 'wayfinding.svg', 'bookmark.svg', 'hours.svg', 'thanks.svg', 'announcement.svg')}),
    'design-drive-1p8xAio6t_S8s45mA8b4AVSQGm9VnFtxW':('design-07/35',{k:'solution/'+k for k in ('defense-checklist.svg', 'defense-preview.html')}),
    'design-drive-1vecwh2-em9CxDQ51x8iDmRi3zlUC6j-6':('design-06/27',{n:'solution/'+n for n in ('kinetic-starter.blend', 'kinetic-example.blend', 'kinetic-preview.png')}),
    'design-drive-1mZBBmLKYeJhvth2Ux7XPldEQT2npiDEL':('design-06/26',{n:'solution/'+n for n in ('switch-render-scene.blend', 'panel-gallery.png', 'panel-close.png')}),
    'design-drive-1ZczegGqVjgQzB-kuKKjBNvZZPvhXRKzP':('design-05/24',{n:'solution/'+n for n in ('signal-shader-starter.blend', 'signal-shader-example.blend', 'signal-comparison.png')}),
    'design-drive-153u4h4lkxNajDL3GFZCt8sBUP3fXQ02g':('design-05/21',{n:'solution/'+n for n in ('space-shift-starter.svg', 'space-shift-example.svg', 'preview-64-gray.png')}),
    'game-development-drive-1WBkM-GCZXpGhWINby2icqIQ8pABkY-B4':('game-03/15',{'robot-trip.sb3':'solution/Поездка-робота.sb3'}),
    'game-development-drive-1hkSeNYEQZwJuT0QLyf2gi9Yf_Qo69QTL':('game-01/01',{'robot-launch-log.txt':'solution/robot-launch-log.txt'}),
    'game-development-drive-1F0pEDNkSR2T-KXxU6RICD8JhJyMaamGI':('game-01/02',{'dispatch-panel.sb3':'solution/dispatch-panel.sb3'}),
    'game-development-drive-1jTUjBRqO9lJq40bUrjU15LTVdKMfmoOi':('game-03/13',{k:'solution/'+k for k in ('diver-archive-starter.sb3', 'diver-archive.sb3')}),
    'game-development-drive-1ADwaAVVrMb16gJtDOqhiCMBkEHPiRR_O':('game-03/14',{k:'solution/'+k for k in ('weather-road-starter.sb3', 'weather-road.sb3')}),
    'game-development-drive-1YCccGBbihcPM6_TFfYYYt_kJx0G451pW':('game-05/21',{k:'solution/'+k for k in ('agent-starter.svg', 'agent-example.svg')}),
    'game-development-drive-1iMLXo_0VF7HrZVcz59_m6_rRcVfwCXtR':('game-05/22',{k:'solution/'+k for k in ('pavilion-starter.svg', 'pavilion-example.svg')}),
    'game-development-drive-1sMTl20_gS6R__05bLLmDKtJzAENK4njU':('game-05/23',{k:'solution/'+k for k in ('lesson-23-starter.svg', 'lesson-23-map.svg', 'lesson-23-views.svg')}),
    'game-development-drive-1AJPCLC9ByjWrWq5FjMHR0OH9lbf0-EuG':('game-05/24',{k:'solution/'+k for k in ('lesson-24-starter.svg', 'lesson-24-map.svg')}),
    'game-development-drive-1e8nWVvUkrtc8PzR8XCko3geDu0DL9i38':('game-04/16',{k:'solution/'+k for k in ('token-starter.vox', 'token-notch.vox', 'token-tab.vox', 'token-relief.vox', 'tokens-views.png')}),
    'game-development-drive-1VRjGfaw-5V7w_uZ-r1IP_KBg96EXRPdi':('game-04/17',{k:'solution/'+k for k in ('pavilion-starter.vox', 'lunar-pavilion.vox', 'pavilion-views.png')}),
    'game-development-drive-1UmYxhgFCbgPRCsl9gECox69db40CauOX':('game-02/08',{'lunar-jump.sb3':'solution/lunar-jump.sb3'}),
    'game-development-drive-1SqySepIRBFb-2olfGI_HJo_OCFelGN_1':('game-02/09',{'polar-station.sb3':'solution/polar-station.sb3'}),
    'game-development-drive-1wKkSkQMoNtsJV_oPazLsauNOWzT8n_uj':('game-02/06',{'weather-tag-sorter.sb3':'solution/weather-tag-sorter.sb3'}),
    'game-development-drive-1rNFNBVYCLjo69xnIUz7useR4OrnuDQfL':('game-01/03',{'river-crossing.sb3':'solution/river-crossing.sb3'}),
    'game-development-drive-1M8n1eXyzrRa7Vosu7c0E6YZMWhWacNSI':('game-01/04',{'night-station.sb3':'solution/night-station.sb3'}),
    'game-development-drive-1FYzE534hANDbB7d8EruxI0xI_b44i2h2':('game-01/05',{f'signal-{name}':f'solution/signal-{name}' for name in ('sensor.sb3','base.png','frames.png')})
}
extracts=json.loads(Path('src/native-project-downloads.json').read_text('utf8'))
tk_projects={
    'python-lesson-19': {'19/wave-lab.py':1},
    'python-lesson-20': {'20/volunteer-center.py':1},
    'python-lesson-21': {'21/exhibit-planner.py':1},
    'python-lesson-22': {'22/contrast-lab.py':1,'22/light-pattern.py':2,'22/battery-simulator.py':3},
}
from ast import parse as parse_ast, walk as walk_ast, Import, ImportFrom
for lesson,files in tk_projects.items():
    pack=json.loads(local('lesson-packs/block-04.json').read_text('utf8'))['lessons'][lesson]
    expected=set()
    for name,n in files.items():
        path='lesson-packs/block-04/'+name
        archive=f'lesson-packs/block-04/{name.split("/")[0]}/project-{n}.zip'
        expected.add(archive)
        assert archive in {a.get('projectPath') for a in pack['projects']}
        rows=extracts[lesson][archive]
        assert len(rows)==1 and rows[0]['path']==path and set(rows[0])=={'path','label'}
        assert re.fullmatch(r'Скачать [^<>]+ \(\.py\)',rows[0]['label']),path
        f=local(path)
        data=f.read_bytes()
        with ZipFile(local(archive)) as z:
            assert f not in direct_paths and len(data)<5000 and data==z.read('main.py')
        check_text(name,data)
        roots=[i.name for x in walk_ast(parse_ast(data)) if isinstance(x,Import) for i in x.names]
        expected_imports=['turtle','math'] if name=='19/wave-lab.py' else ['tkinter']
        assert roots==expected_imports and not any(isinstance(x,ImportFrom) for x in walk_ast(parse_ast(data))),path
        direct_paths.add(f)
    assert set(extracts[lesson])==expected
    del extracts[lesson]

# Pure terminal projects, each an exact copy of its verified solution archive.
terminal_projects = {
    27: {2: 'subtitle-editor'},
    28: {1: 'concert-setlist', 2: 'color-tokens'},
    29: {1: 'trip-expenses', 2: 'task-dependencies', 3: 'word-ladder'},
    32: {1: 'mosaic-editor'},
    33: {1: 'workstation-planner'},
    35: {1: 'studio-booking'},
}
for number, projects in terminal_projects.items():
    block = 'block-05' if number <= 29 else 'block-06'
    console_pack = json.loads(local(f'lesson-packs/{block}.json').read_text('utf8'))['lessons']
    lesson = f'python-lesson-{number}'
    folder = f'lesson-packs/{block}/{number}/'
    expected = {}
    for card, filename in projects.items():
        project = console_pack[lesson]['projects'][card-1]
        archive = folder + f'project-{card}.zip'
        path = folder + filename + '.py'
        assert project['projectPath'] == archive
        expected[archive] = [{'path':path,'label':'Скачать готовую программу (.py)'}]
        f = local(path)
        data = f.read_bytes()
        assert f not in direct_paths and len(data) < 4000
        check_text(path, data)
        nodes = list(ast.walk(ast.parse(data)))
        assert not any(isinstance(n,(ast.Import,ast.ImportFrom)) for n in nodes)
        assert not any(isinstance(n,ast.Name) and n.id in {'open','exec','eval','compile','__import__','getattr'} for n in nodes)
        assert project['solution'].strip() == data.decode().strip()
        with ZipFile(local(archive)) as z:
            assert set(z.namelist()) == {'main.py','Задание.md','README.md'}
            assert z.read('main.py') == data
            assert z.read('Задание.md') == local(project['taskPath']).read_bytes()
        direct_paths.add(f)
    assert extracts.pop(lesson) == expected

# The exact tested GIF can be viewed without installing Python or Pillow.
animation_folder = 'lesson-packs/block-06/34/project-1'
animation_archive = animation_folder + '.zip'
animation_path = animation_folder + '/Результат.gif'
animation_project = json.loads(local('lesson-packs/block-06.json').read_text('utf8'))['lessons']['python-lesson-34']['projects'][0]
assert animation_project['previewPath'] == animation_path and animation_project['projectPath'] == animation_archive
assert extracts.pop('python-lesson-34') == {
    animation_archive: [{'path': animation_path, 'label': 'Скачать готовую анимацию (.gif)'}]
}
with ZipFile(local(animation_archive)) as z:
    assert z.read('Результат.gif') == local(animation_path).read_bytes()

# Independently usable offline previews, not byte extracts of the split source ZIP.
for n,name in {31:'volunteer-board',32:'exhibition-planner',33:'light-scenes',34:'workshop-inventory'}.items():
    lesson=f'web-development-lesson-{n}'
    folder=f'lesson-packs/web-07/{n}/'
    archive=folder+'project-solutions.zip'
    pack=json.loads(local('lesson-packs/web-07.json').read_text('utf8'))['lessons'][lesson]
    assert lesson in L and archive in {a.get('projectPath') for a in pack['projects']}
    path=folder+name+'.html'
    assert extracts.pop(lesson)=={archive:[{'label':'Скачать готовый проект (.html)','path':path}]}
    f=local(path)
    data=f.read_bytes()
    check_text(f.name,data)
    assert f not in direct_paths and len(data)<10000
    assert len(re.findall(br'<script>',data))==1 and data.count(b'</script>')==1
    assert not re.search(br'http[s]?://|http-equiv|url\s*\(|<(?:iframe|object|embed|link|base)\b|\b(?:src|href|action|formaction|on[a-z]+)\s*=|\b(?:fetch|eval|XMLHttpRequest|WebSocket)\s*\(',data,re.I)
    direct_paths.add(f)

# Reviewed writable offline workbooks complement the original text-only ZIPs.
for n,group,name in ((13,'web-03','afisha-workbook'),(37,'web-08','defense-workbook')):
    lesson=f'web-development-lesson-{n}'
    folder=f'lesson-packs/{group}/{n}/'
    archive=folder+'project-solutions.zip'
    pack=json.loads(local(f'lesson-packs/{group}.json').read_text('utf8'))['lessons'][lesson]
    assert archive in {a.get('projectPath') for a in pack['projects']}
    path=folder+name+'.html'
    offline=folder+name+'-offline.zip'
    assert extracts.pop(lesson)=={archive:[
        {'label':'Скачать рабочий лист (.html)','path':path},
        {'label':'Скачать рабочий лист для работы без интернета (.zip)','path':offline},
    ]}
    with ZipFile(local(offline)) as bundle:
        assert bundle.testzip() is None
        assert bundle.namelist()==[name+'.html','КАК-ОТКРЫТЬ.txt']
        assert bundle.read(name+'.html')==local(path).read_bytes()
        check_text('КАК-ОТКРЫТЬ.txt',bundle.read('КАК-ОТКРЫТЬ.txt'))
    pack_archives.add(local(offline))
    public.add(local(offline))
    f=local(path)
    data=f.read_bytes()
    check_text(f.name,data)
    assert f not in direct_paths and len(data)<10000 and data.count(b'<script>')==data.count(b'</script>')==1
    assert b'createObjectURL(new Blob' in data and br"link.setAttribute('href',file)" in data
    assert not re.search(br'http[s]?://|http-equiv|\burl\s*\(|<(?:iframe|object|embed|link|base)\b|\b(?:src|href|action|formaction|on[a-z]+)\s*=|\b(?:fetch|eval|XMLHttpRequest|WebSocket)\s*\(',data,re.I),path
    direct_paths.add(f)

# Ready-to-open Web project downloads and exact source parity.
for n,name in {36:'boardgame-exchange',38:'beacon-panel',40:'radio-club'}.items():
    lesson=f'web-development-lesson-{n}'
    folder=f'lesson-packs/web-08/{n}/'
    archive=folder+'project-solutions.zip'
    pack=json.loads(local('lesson-packs/web-08.json').read_text('utf8'))['lessons'][lesson]
    assert lesson in L and archive in {a.get('projectPath') for a in pack['projects']}
    path=folder+name+'.html'
    label='Скачать демо (.html)' if n==40 else 'Скачать готовый проект (.html)'
    assert extracts.pop(lesson)=={archive:[{'label':label,'path':path}]}
    f=local(path)
    data=f.read_bytes()
    check_text(f.name,data)
    unexpected=br'http[s]?://|http-equiv|url\s*\(|<(?:iframe|object|embed|link|base)\b|\b(?:src|href|action|formaction|on[a-z]+)\s*=|\b(?:fetch|eval|XMLHttpRequest|WebSocket)\s*\('
    assert f not in direct_paths and len(data)<6000 and not re.search(unexpected,data,re.I)
    with ZipFile(local(archive)) as z:
        expected=z.read('index.html')
        if n==40:
            for script in ('data.js','render.js'):
                tag=f'<script src="{script}"></script>'.encode('ascii')
                assert expected.count(tag)==1
                expected=expected.replace(tag,b'<script>\n'+z.read(script).strip()+b'\n    </script>')
        assert expected==data
    count=2 if n==40 else 1
    assert data.count(b'<script>')==count and data.count(b'</script>')==count
    direct_paths.add(f)

# Paint: the blank PNG belongs to the starter archive, never the answer ZIP.
paint_lesson='pc-user-drive-1GEWK4QOnEbYEIwE11oVAyvmGGPa63LBD'
paint_dir='lesson-packs/pc-01/05/'
paint_solution=paint_dir+'project-solutions.zip'
paint_starter=paint_dir+'project-starter.zip'
paint_pack=json.loads(local('lesson-packs/pc-01.json').read_text('utf8'))['lessons'][paint_lesson]['projects'][0]
assert paint_lesson in L and (paint_pack['starterPath'],paint_pack['projectPath'])==(paint_starter,paint_solution)
paint_rows=extracts.pop(paint_lesson)
assert set(paint_rows)=={paint_solution}
paint_specs=(
    ('00-lighthouse-starter.png','Скачать заготовку для Paint (.png)',paint_starter,'starter/'),
    ('01-off.png','Скачать пример 1: выключен (.png)',paint_solution,'solution/'),
    ('02-on.png','Скачать пример 2: жёлтый (.png)',paint_solution,'solution/'),
    ('03-flash.png','Скачать пример 3: вспышка (.png)',paint_solution,'solution/'),
)
assert paint_rows[paint_solution]==[{'path':paint_dir+n,'label':label} for n,label,_,_ in paint_specs]
from pc_pack import validate_paint_png
for name,label,archive,member in paint_specs:
    f=local(paint_dir+name)
    assert f not in direct_paths
    data=f.read_bytes()
    validate_paint_png(name,data)
    with ZipFile(local(archive)) as z:
        assert data==z.read(member+name)
    direct_paths.add(f)

workshop_lesson='pc-user-drive-1HgdefnWD_adj1mla5HDLdK_9320nyg2v'
workshop_dir='lesson-packs/pc-12/56/'
workshop_solution=workshop_dir+'project-solutions.zip'
workshop_starter=workshop_dir+'project-starter.zip'
workshop_pack=json.loads(local('lesson-packs/pc-12.json').read_text('utf8'))['lessons'][workshop_lesson]['projects'][0]
assert workshop_lesson in L and (workshop_pack['starterPath'],workshop_pack['projectPath'])==(workshop_starter,workshop_solution)
workshop_rows=extracts.pop(workshop_lesson)
workshop_specs=(
    ('workshop-starter.xlsx','Скачать заготовку мастерской (.xlsx)',workshop_starter,'starter/'),
    ('workshop-example.xlsx','Скачать рабочий пример мастерской (.xlsx)',workshop_solution,'solution/'),
)
assert workshop_rows=={workshop_solution:[{'path':workshop_dir+n,'label':label} for n,label,_,_ in workshop_specs]}
for name,label,archive,member in workshop_specs:
    f=local(workshop_dir+name)
    assert f not in direct_paths and f.stat().st_size<12000
    with ZipFile(local(archive)) as z:
        assert z.read(member+name)==f.read_bytes()
    direct_paths.add(f)

assert set(extracts)==set(approved_project_extracts)
for lesson,(folder,members) in approved_project_extracts.items():
    group=folder.split('/')[0]
    pack=json.loads(local(f'lesson-packs/{group}.json').read_text('utf8'))['lessons'][lesson]
    assert lesson in L
    directory=f'lesson-packs/{folder}/'
    archive=directory+'project-solutions.zip'
    assert archive in {a.get('projectPath') for a in pack['projects']}
    assert set(extracts[lesson])=={archive}
    rows=extracts[lesson][archive]
    assert len(rows)==len(members) and {row['path'] for row in rows}=={directory+n for n in members}
    with ZipFile(local(archive)) as z:
        for row in rows:
            if 'previewOnly' in row:
                assert set(row)=={'path','label','previewOnly'} and row['previewOnly'] is True
                assert (folder,row['path']) in {
                    ('design-06/28',directory+'radio-preview.html'),
                    ('design-06/30',directory+'quiet-preview.html'),
                    ('design-07/35',directory+'defense-preview.html'),
                    ('pc-09/44',directory+'museum-poster.html'),
                    ('pc-12/57',directory+'museum-guide.html'),
                    ('game-04/18',directory+'game-18-grid-lab.html'),
                    ('game-04/19',directory+'game-19-grid-lab.html'),
                    ('game-04/20',directory+'game-20-grid-lab.html'),
                    ('game-06/29',directory+'station.html'),
                    ('game-06/30',directory+'museum-gate.html'),
                    ('game-07/31',directory+'delivery.html'),
                }
            else:
                assert set(row)=={'path','label'}
            assert re.fullmatch(r'Скачать [^<>]+ \(\.[a-z0-9]+\)',row['label'])
            f=local(row['path'])
            assert row['label'].endswith(f'({f.suffix})') and f not in direct_paths
            data=f.read_bytes()
            assert data==z.read(members[f.name]) and len(data)<=(55000 if folder in ('design-04/16','pc-10/50') else 230000 if folder in ('pc-03/11','pc-03/12','pc-03/13','pc-03/14') else 230000 if folder in ('pc-05/21','pc-11/51','pc-11/52') else 370000 if folder in ('design-03/14','design-03/15','design-04/17') else 140000 if folder in ('pc-07/33','pc-07/34','pc-07/35') else 230000 if folder in ('design-05/22','design-05/23','design-05/24','design-05/25','design-06/26','design-06/27','game-04/16','game-04/17','game-10/47','game-11/53') else 40000)
            if folder in ('design-04/16','design-04/18','design-04/20'):
                from design_native_fill import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder in ('design-03/11','design-03/12','design-03/13'):
                from design_powerpoint_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder in ('design-03/14','design-03/15','design-04/17'):
                from design_photoshop_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder.startswith('design-07/'):
                from design_brand_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder in ('design-06/28','design-06/29','design-06/30'):
                from design_tilda_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder in ('pc-02/06','pc-08/36'):
                from pc_navigation_badge_pack import validate_asset
                validate_asset(int(folder[-2:]), f.name, data, check_text)
            elif folder in ('pc-01/01','pc-01/02','pc-01/03','pc-01/04','pc-02/07','pc-02/10'):
                assert f.suffix=='.txt' and 20<len(data)<8192
                check_text(f.name,data)
                if f.name=='propusk.txt':
                    assert data.decode('utf-8').splitlines()==['Команда Маяк','Урок 02','Код: map','Место: стол 3']
            elif folder in ('pc-02/08','pc-09/41'):
                from pc_museum_paper_pack import validate_asset
                validate_asset(int(folder[-2:]), f.name, data, check_text)
            elif folder=='pc-10/50':
                from pc_museum_floor import validate_asset
                validate_asset(f.name, data)
            elif folder=='pc-10/49':
                from pc_island_plan import validate_asset
                validate_asset(f.name, data, check_text)
            elif folder in ('pc-09/43','pc-09/44','pc-12/57'):
                from pc_exhibit_pack import validate_asset
                validate_asset(int(folder[-2:]), f.name, data, check_text)
            elif folder in ('game-04/18','game-04/19','game-04/20'):
                from game_grid_chat_pack import validate_asset
                validate_asset(int(folder[-2:]), f.name, data, check_text)
            elif folder in ('game-05/25','game-06/26','game-06/27','game-06/28'):
                from game_tester_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder in ('game-06/29','game-06/30','game-07/31'):
                from game_competition_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder=='web-04/20':
                assert f.name=='git-lab.sh' and row['label']=='Скачать готовый пример для Git Bash (.sh)'
                check_text(f.name,data)
                assert data.startswith(b'#!/usr/bin/env bash\n') and b'\r' not in data
            elif f.suffix=='.html':
                check_text(f.name,data)
                assert not re.search(br'http-equiv|url\s*\(',data,re.I)
                if lesson in {'web-development-lesson-12','web-development-lesson-17','web-development-lesson-22'}:
                    assert not re.search(br'<(?:script|iframe|object|embed|link|base)\b|formaction\s*=|src\s*=|action\s*=|<button(?![^>]*type=["\x27]reset["\x27])',data,re.I)
                    parser=ExampleHtml()
                    parser.feed(data.decode('utf8'))
                    parser.close()
                    assert all(ref.startswith('#') and ref[1:] in parser.ids for ref in parser.refs)
                else:
                    parser=StaticHtml()
                    parser.feed(data.decode('utf8'))
                    parser.close()
                    assert not parser.links
            elif folder in ('pc-05/21','pc-11/51','pc-11/52'):
                from pc_native_visual_pack import validate_asset
                validate_asset(folder,f.name,data,check_text)
            elif folder in ('pc-03/11','pc-03/12','pc-03/13','pc-03/14'):
                from pc_voxel_scratch_pack import validate_asset
                validate_asset(folder,f.name,data,check_text)
            elif folder in ('pc-03/15','pc-04/16','pc-05/24','pc-06/26'):
                from pc_offline_activities_pack import validate_asset
                validate_asset(folder,f.name,data,check_text)
            elif folder in ('pc-06/29','pc-06/30','pc-11/55'):
                from pc_native_17_30_pack import validate_asset
                validate_asset(folder,f.name,data,check_text)
            elif folder in ('pc-04/20','pc-05/23'):
                from pc_native_20_23_pack import validate_asset
                validate_asset(folder,f.name,data,check_text)
            elif folder in ('pc-07/33','pc-07/34','pc-07/35'):
                from pc_visual import validate_layered_file
                validate_layered_file(f.name,data)
            elif folder in ('design-02/09','design-02/10'):
                from design_storyboard_pack import validate_asset
                validate_asset(int(folder[-2:]),f.name,data,check_text)
            elif folder=='design-02/08':
                from cassette_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder=='design-04/19':
                from maple_pack import validate_asset
                validate_asset(f.name,data,check_text)
                if f.name=='maple-book-starter.svg':
                    with ZipFile(local(directory+'project-starter.zip')) as starter:
                        assert data==starter.read('starter/книга.svg')
            elif folder in ('design-05/22','design-05/23'):
                from design_voxel_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder=='design-06/27':
                from blender_kinetic_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder in ('design-05/25','design-06/26'):
                from blender_panel_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder=='design-05/24':
                from blender_signal_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder=='design-05/21':
                from sticker_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder=='design-02/07':
                if f.name=='orbit-example.png':
                    from pc_pack import validate_orbit_png
                    validate_orbit_png(data)
                else:
                    check_text(f.name,data)
                    e=ET.fromstring(data)
                    assert e.tag=='{http://www.w3.org/2000/svg}svg'
                    assert [e.get(k) for k in ('width','height','viewBox')]==['180','180','0 0 180 180']
                    for n in e.iter():
                        assert n.tag.split('}')[-1] in {'svg','title','defs','clipPath','mask','rect','circle','g','path','text'}
                        assert not any(key.startswith('on') or 'href' in key or key in {'style','src'} for key in n.attrib)
                        for val in n.attrib.values():
                            assert not re.search(r'url\s*\((?!#(?:stripe-mask|planet-subtraction)\))',val,re.I)
                    ids={n.get('id'):n for n in e.iter() if n.get('id')}
                    assert [ids[k].get('r') for k in ('planet-66','cutout-54')]==['33','27']
                    if f.name=='orbit-example.svg':
                        assert ids['stripe-group'].get('clip-path')=='url(#stripe-mask)'
                        assert ids['planet-66'].get('mask')=='url(#planet-subtraction)'
                        assert 'z' not in ids['open-orbit'].get('d').lower()
                    else:
                        assert {'mask-shape-140','stripe-one','stripe-two','stripe-three'}<=ids.keys()
                        assert not ({'stripe-mask','planet-subtraction','open-orbit'}&ids.keys())
            elif folder in ('game-05/21','game-05/22','game-05/23','game-05/24'):
                from minecraft_plan_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder in ('game-08/39','game-08/40','game-09/41','game-09/42'):
                from roblox_intro_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder in ('game-09/43','game-10/46','game-10/47','game-10/48'):
                from game_production_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder in ('game-10/49','game-10/50','game-11/51','game-11/52','game-11/53'):
                from game_story_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder in ('game-12/59', 'game-12/60', 'game-13/61', 'game-13/62', 'game-13/63'):
                from game_archive_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder in ('game-02/07', 'game-02/10', 'game-03/11', 'game-03/12'):
                from game_paper_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder in ('game-13/64', 'game-13/65', 'game-14/66', 'game-14/67'):
                from game_masterclass_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder in ('game-07/32', 'game-07/33', 'game-07/34', 'game-07/35'):
                from game_algorithm_print_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder in ('game-08/36', 'game-08/37', 'game-08/38'):
                from game_reasoning_print_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder in ('game-11/54','game-11/55','game-12/56','game-12/57','game-12/58'):
                from game_beacon_greenhouse_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif f.suffix=='.svg':
                check_text(f.name,data)
                assert not re.search(br'url\s*\((?!#)',data,re.I)
                if folder in ('design-01/02','design-01/03','design-01/04','design-01/05','design-02/06'):
                    size={'02':(360,180),'03':(380,180),'04':(320,240),'05':(360,260),'06':(1000,376)}[folder[-2:]]
                    e=ET.fromstring(data)
                    assert e.tag=='{http://www.w3.org/2000/svg}svg'
                    assert tuple(int(e.get(k)) for k in ('width','height'))==size
                    assert e.get('viewBox')=='0 0 %d %d'%size
                    for n in e.iter():
                        assert n.tag.split('}')[-1] in {'svg','title','desc','rect','g','text'}
                        assert not any(key.startswith('on') or 'href' in key for key in n.attrib)
                    assert sum(n.tag.endswith('}text') for n in e.iter())>=3
            elif f.name=='robot-launch-log.txt':
                check_text(f.name,data)
                assert data.decode('utf8').splitlines()==['Миссия 07: Снег','Старт: 09:05','Связь: OK','Финиш: 09:20']
            elif folder in ('game-04/16','game-04/17'):
                from game_voxel_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif folder in ('game-03/13','game-03/14'):
                from scratch_routes_pack import validate_asset
                validate_asset(f.name,data,check_text)
            elif f.name in {'signal-sensor.sb3','signal-base.png','signal-frames.png'}:
                from scratch_sensor import png_size,validate_sensor
                if f.name=='signal-sensor.sb3':
                    frames=validate_sensor(data,check_text)
                    assert frames==[z.read(f'solution/frame-{i}.png') for i in range(4)]
                    assert frames[0]==z.read('solution/signal-base.png')
                else:png_size(data,24 if f.name=='signal-base.png' else 96,24)
            else:
                assert f.suffix=='.sb3'
                flavor={'lunar-jump.sb3':'lunar','polar-station.sb3':'polar','weather-tag-sorter.sb3':'weather','dispatch-panel.sb3':'dispatch','robot-trip.sb3':'robot','river-crossing.sb3':'river','night-station.sb3':'night'}[f.name]
                validate_scratch_sample(data,check_text,flavor)
            direct_paths.add(f)
# Only these reviewed lesson projects may reach the browser's no-network runner.
runs=json.loads(Path('src/lesson-project-runs.json').read_text('utf8'))
approved_run_files={
    1:(1,'console-trailer',0),2:(1,'release-card',4),3:(1,'video-memory',3),
    4:(1,'upload-batches',3),6:(2,'photo-print',4),7:(2,'video-edit-helper',3),
    8:(2,'studio-dispatcher',5),12:(3,'stream-check',6),
    13:(3,'warehouse-robot',5),14:(3,'workshop-cost',5)
}
extended_runs={
    '9–10':(2,'9-10',1,'europa-contact',3,set()),
    '19':(4,'19',2,'rental-counter',7,set()),
    '27':(5,'27',1,'electronic-sign',6,{'row','preview'}),
    '31':(6,'31',1,'filming-schedule',6,{'plan'})
}
run_specs={str(i):(block,str(i),1,stem,inputs,{'base_cost','order_cost','show_quote'} if i==14 else set())
           for i,(block,stem,inputs) in approved_run_files.items()}
run_specs.update(extended_runs)
assert set(runs)=={f'python-lesson-{i}' for i in run_specs}
for i,(block,folder_number,archive_index,stem,input_count,desired_defs) in run_specs.items():
    lesson=f'python-lesson-{i}'
    run=runs[lesson]
    assert set(run)=={'projectPath','path','sha','inputs','expected'}
    folder=f'lesson-packs/block-{block:02d}/{folder_number}/'
    assert run['projectPath']==folder+f'project-{archive_index}.zip'
    assert run['path']==folder+stem+'.py'
    f=local(run['path'])
    data=f.read_bytes()
    assert len(data)<2400 and f not in direct_paths
    pack=json.loads(local(f'lesson-packs/block-{block:02d}.json').read_text('utf8'))['lessons'][lesson]['projects'][archive_index-1]
    with ZipFile(local(run['projectPath'])) as z:
        assert data==z.read('solution.py' if block<3 else 'main.py') and pack['projectPath']==run['projectPath']
    check_text(f.name,data)
    assert hashlib.sha256(data).hexdigest()==run['sha']
    tree=ast.parse(data)
    safe_nodes=(ast.Module,ast.Expr,ast.Call,ast.Load,ast.Store,ast.BinOp,ast.Add,ast.Sub,
                ast.Mult,ast.Div,ast.FloorDiv,ast.Mod,ast.Constant,ast.Name,ast.Assign,
                ast.AugAssign,ast.Compare,ast.Eq,ast.NotEq,ast.Gt,ast.Lt,ast.LtE,ast.If,
                ast.BoolOp,ast.And,ast.Or,ast.For,ast.While,ast.UnaryOp,ast.Not,ast.USub,
                ast.FunctionDef,ast.arg,ast.arguments,ast.Return)
    extended_nodes={'19':(ast.GtE,ast.Break,ast.Try,ast.ExceptHandler,ast.Continue),
                    '27':(ast.GtE,ast.Break,ast.NotIn,ast.Subscript,ast.Slice),
                    '31':(ast.Break,ast.Subscript,ast.Try,ast.ExceptHandler)}
    assert all(isinstance(n,safe_nodes+extended_nodes.get(i,())) for n in ast.walk(tree))
    if i in {'19','31'}:
        handlers = [n for n in ast.walk(tree) if isinstance(n, ast.ExceptHandler)]
        assert len(handlers) == 1 and isinstance(handlers[0].type, ast.Name)
        assert handlers[0].type.id == 'ValueError' and handlers[0].name is None
        tries = [n for n in ast.walk(tree) if isinstance(n, ast.Try)]
        assert len(tries) == 1 and not tries[0].orelse and not tries[0].finalbody
        assert pack['solution'].strip() == data.decode().strip()
    assert all(not n.id.startswith('_') for n in ast.walk(tree) if isinstance(n,ast.Name))
    actual_defs={n.name for n in ast.walk(tree) if isinstance(n,ast.FunctionDef)}
    assert actual_defs==desired_defs
    assert all(not n.decorator_list and not n.returns for n in ast.walk(tree) if isinstance(n,ast.FunctionDef))
    functions=desired_defs|{'input','print','int','min','max','range'}|({'len'} if i in {'27','31'} else set())
    assert all(isinstance(n.func,ast.Name) and n.func.id in functions for n in ast.walk(tree) if isinstance(n,ast.Call))
    assert len(run['inputs'])==input_count and all(isinstance(v,str) and 0<len(v)<100 and v.isprintable() for v in run['inputs'])
    assert isinstance(run['expected'],str) and 0<len(run['expected'])<(700 if i in extended_runs else 300)
    direct_paths.add(f)
from unity_project_supplements import validate_unity_project_supplements
unity_archives, unity_labs = validate_unity_project_supplements(local, check_text, L)
pack_archives.update(unity_archives)
public.update(unity_archives)
direct_paths.update(unity_labs)
from unity_platformer_supplements import validate_unity_platformer_supplements
platformer_archives, platformer_assets = validate_unity_platformer_supplements(local, check_text, L)
pack_archives.update(platformer_archives)
public.update(platformer_archives)
direct_paths.update(platformer_assets)
from unity_rehearsal_supplements import validate_unity_rehearsal_supplements
rehearsal_archives, rehearsal_assets = validate_unity_rehearsal_supplements(local, check_text, L)
pack_archives.update(rehearsal_archives)
public.update(rehearsal_archives)
direct_paths.update(rehearsal_assets)
from unity_browser_supplements import validate_unity_browser_supplements
browser_archives, browser_assets = validate_unity_browser_supplements(local, check_text, L)
pack_archives.update(browser_archives)
public.update(browser_archives)
direct_paths.update(browser_assets)
from unity_console_supplements import validate_unity_console_supplements
console_archives, console_assets = validate_unity_console_supplements(local, check_text, L)
pack_archives.update(console_archives)
public.update(console_archives)
direct_paths.update(console_assets)
# The exact library-authored Design GLB sample has embedded geometry only.
import struct
design_glb=local('courses/design/materials/design-8002/signal-shader-preview.glb')
raw=design_glb.read_bytes()
assert len(raw)<200000 and struct.unpack_from('<4sII',raw)==(b'glTF',2,len(raw))
chunk_size,chunk_type=struct.unpack_from('<II',raw,12)
assert chunk_type==0x4e4f534a
gltf=json.loads(raw[20:20+chunk_size])
assert len(gltf['meshes'])==len(gltf['materials'])==3
assert len(gltf['buffers'])==1 and not gltf['buffers'][0].get('uri') and not gltf.get('images')
assert gltf['materials'][0]['pbrMetallicRoughness']['roughnessFactor']>.69
assert gltf['materials'][1]['pbrMetallicRoughness']['roughnessFactor']==.25
assert next(a for a in materials if a['id']=='design-8002')['downloadFiles']==[design_glb.relative_to(p).as_posix()]
direct_paths.add(design_glb)
# A Design reference-board kit has vector assets, not a Python solution.
board_card=next(a for a in materials if a['id']=='design-8107')
board_root='courses/design/materials/design-8107/'
board_svg=[local(board_root+name) for name in ('reference-board-starter.svg','reference-board-example.svg')]
board_bundle=local(board_root+'reference-board-offline.zip')
assert board_card['downloadFiles']==[f.relative_to(p).as_posix() for f in (*board_svg,board_bundle)]
assert len(board_card['lessonIds'])==4
for f in board_svg:
    doc=ET.parse(f).getroot()
    assert doc.attrib['viewBox']=='0 0 1440 920'
    assert {node.get('id') for node in doc.iter() if (node.get('id') or '').startswith('ref-')}=={f'ref-{i}' for i in range(1,7)}
    assert all(node.tag.split('}')[-1] in ('svg','title','desc','rect','text','path','circle','g') and all(not key.lower().startswith(('on','href','{')) for key in node.attrib) for node in doc.iter()),f
with ZipFile(board_bundle) as board_zip:
    assert board_zip.testzip() is None
    assert board_zip.namelist()==['НАЧНИТЕ.txt',*[f.name for f in board_svg],'reference-board-example.png']
    assert all(board_zip.read(f.name)==f.read_bytes() for f in board_svg)
    readme=board_zip.read('НАЧНИТЕ.txt')
    check_text('НАЧНИТЕ.txt',readme)
    assert 'шесть' in readme.decode('utf8')
    assert struct.unpack_from('>8sI4sII',board_zip.read('reference-board-example.png'))==(b'\x89PNG\r\n\x1a\n',13,b'IHDR',1080,690)
pack_archives.add(board_bundle)
moon_card=next(a for a in materials if a['id']=='design-7106')
moon_root='courses/design/materials/design-7106/'
moon_svg=[local(moon_root+name) for name in ('porthole-starter.svg','porthole-example.svg')]
moon_bundle=local(moon_root+'porthole-kit.zip')
assert moon_card['downloadFiles']==[f.relative_to(p).as_posix() for f in (*moon_svg,moon_bundle)]
assert moon_card['demo']['url']=='https://boolean.method.ac/' and len(moon_card['lessonIds'])==3
for f in moon_svg:
    doc=ET.parse(f).getroot()
    assert doc.attrib['viewBox']=='0 0 192 192'
    assert all(n.tag.split('}')[-1] in ('svg','title','desc','path','circle') and all(not key.lower().startswith(('on','href','{')) for key in n.attrib) for n in doc.iter()),f
    ids={n.get('id') for n in doc.iter() if n.get('id')}
    assert ids==({'crescent','porthole-rim'} if f.name.endswith('example.svg') else {'moon-disc','moon-cut','window-clip','porthole-rim'})
with ZipFile(moon_bundle) as moon:
    assert moon.namelist()==[*[f.name for f in moon_svg],'porthole-example.png','README.txt'] and moon.testzip() is None
    assert all(moon.read(f.name)==f.read_bytes() for f in moon_svg)
    check_text('README.txt',moon.read('README.txt'))
    assert struct.unpack_from('>8sI4sII',moon.read('porthole-example.png'))==(b'\x89PNG\r\n\x1a\n',13,b'IHDR',384,384)
pack_archives.add(moon_bundle)
compare_card=next(a for a in materials if a['id']=='design-7108')
compare_root='courses/design/materials/design-7108/'
compare_svg=local(compare_root+'club-cards-starter.svg')
compare_zip=local(compare_root+'club-cards-practice.zip')
assert compare_card['downloadFiles']==[f.relative_to(p).as_posix() for f in (compare_svg,compare_zip)]
assert compare_card['demo']['url']=='https://cantunsee.space/' and len(compare_card['lessonIds'])==3
compare_doc=ET.parse(compare_svg).getroot()
assert compare_doc.attrib['viewBox']=='0 0 746 452'
assert all(node.tag.split('}')[-1] in ('svg','title','style','rect','text','path','g') and all(not key.lower().startswith(('on','href','{')) for key in node.attrib) for node in compare_doc.iter())
assert {node.get('id') for node in compare_doc if (node.get('id') or '').startswith('card-')}=={'card-А','card-Б'}
assert 'url(' not in compare_svg.read_text('utf8')
with ZipFile(compare_zip) as bundle:
    assert bundle.namelist()==['README.txt',compare_svg.name,'cards-preview.png','answer.txt'] and bundle.testzip() is None
    assert bundle.read(compare_svg.name)==compare_svg.read_bytes()
    for doc_name in ('README.txt','answer.txt'): check_text(doc_name,bundle.read(doc_name))
    assert struct.unpack_from('>8sI4sII',bundle.read('cards-preview.png'))==(b'\x89PNG\r\n\x1a\n',13,b'IHDR',746,452)
pack_archives.add(compare_zip)
web_queue=next(a for a in materials if a['id']=='web-development-6202')
assert web_queue['demo']['url']=='https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Scripting/Test_your_skills/Arrays'
assert web_queue['lessonIds']==['web-development-lesson-27','web-development-lesson-30']
queue_root='courses/web-development/materials/web-development-6202/'
queue_html=local(queue_root+'museum-queue.html')
queue_zip=local(queue_root+'museum-queue-offline.zip')
assert web_queue['downloadFiles']==[queue_root+'museum-queue.html',queue_root+'museum-queue-offline.zip']
queue_data=queue_html.read_bytes()
assert hashlib.sha256(queue_data).hexdigest()=='83f89f12f47fc98d24a60ed2a9a9cc6b67e4a5d5898014db1972d42ca0ae7d29'
assert len(queue_data)<12000 and not re.search(br'<(?:iframe|object|embed|link|base)\b|src\s*=|innerHTML|new Function|\beval\s*\(',queue_data,re.I)
with ZipFile(queue_zip) as bundle:
    assert bundle.namelist()==[queue_html.name,'README.txt'] and bundle.testzip() is None
    assert bundle.read(queue_html.name)==queue_data
    check_text('README.txt',bundle.read('README.txt'))
direct_paths.add(queue_html)
pack_archives.add(queue_zip)
cafe_table=local('courses/web-development/materials/web-development-6212/cafe-table.html')
cafe_data=cafe_table.read_bytes()
assert hashlib.sha256(cafe_data).hexdigest()=='bb1ebb42a55266dbdeb167b9350e2518d10c47cd5663e615cd01eb8e27a01e95'
assert len(cafe_data)<2000 and cafe_data.count(b'scope="col"')==2
assert not re.search(br'<(?:script|iframe|object|embed|link|base)\b|\b(?:src|href)\s*=',cafe_data,re.I)
direct_paths.add(cafe_table)
grid_fifth=next(a for a in materials if a['id']=='web-development-6206')
grid_path='courses/web-development/materials/web-development-6206/fifth-card.html'
grid_html=local(grid_path)
assert grid_fifth['downloadFiles']==[grid_path]
assert grid_fifth['demo']['url']=='https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/CSS_layout/Test_your_skills/Grid'
assert grid_fifth['lessonIds']==['web-development-lesson-16','web-development-lesson-21']
grid_data=grid_html.read_bytes()
assert hashlib.sha256(grid_data).hexdigest()=='35dc149f62ee9974a3dae115cadfbf78b66b6b63e1dba587d8bb2842cc64e15d'
assert len(grid_data)<6500 and grid_data.count(b'<script>')==1
assert not re.search(br'<(?:iframe|object|embed|link|base)\b|\b(?:src|href)\s*=|innerHTML|new Function|\beval\s*\(|\bfetch\s*\(|XMLHttpRequest',grid_data,re.I)
direct_paths.add(grid_html)
single_star_card=next(a for a in materials if a['id']=='unity-development-7106')
single_star_path='courses/unity-development/materials/unity-development-7106/collect-one-star.html'
single_star_sample=local(single_star_path)
single_star_raw=single_star_sample.read_bytes()
assert single_star_card['downloadFiles']==[single_star_path]
assert single_star_card['source']['url']==single_star_card['demo']['url']=='https://learn.unity.com/course/roll-a-ball?version=6.0'
assert len(single_star_raw)<6500 and hashlib.sha256(single_star_raw).hexdigest()=='664d6b43f0efb23f605248ad8ff872d918cc79f18d6e57a7a2a22ed80113e471'
assert not re.search(br'<(?:iframe|object|embed|link|base)\b|\b(?:src|href)\s*=|innerHTML|new Function|\beval\s*\(|\bfetch\s*\(|XMLHttpRequest',single_star_raw,re.I)
direct_paths.add(single_star_sample)
workshop_card=next(a for a in materials if a['id']=='web-development-6807')
workshop_root='courses/web-development/materials/web-development-6807/'
workshop_names=['workshop-checklist-starter.html','workshop-checklist-example.html']
workshop_hashes=['0db8bd04374665df0adfe51f545c2d852d0d17c565d980e514a6a3a21204661f','bbcf590d4d011bfe3d1f5dbd81718b82a8971e02e5e05378ff61269c3bd4e460']
assert workshop_card['downloadFiles']==[workshop_root+n for n in workshop_names]
assert workshop_card['source']['url']=='https://github.com/wesbos/JavaScript30'
assert workshop_card['demo']['url']=='https://github.com/wesbos/JavaScript30/tree/master/10%20-%20Hold%20Shift%20and%20Check%20Checkboxes'
for workshop_name,workshop_hash in zip(workshop_names,workshop_hashes,strict=True):
    workshop_file=local(workshop_root+workshop_name)
    workshop_raw=workshop_file.read_bytes()
    assert len(workshop_raw)<6500 and hashlib.sha256(workshop_raw).hexdigest()==workshop_hash
    assert not re.search(br'<(?:iframe|object|embed|link|base)\b|\b(?:src|href)\s*=|innerHTML|new Function|\beval\s*\(|\bfetch\s*\(|XMLHttpRequest',workshop_raw,re.I)
    direct_paths.add(workshop_file)
box_width_card=next(a for a in materials if a['id']=='web-development-7004')
box_width_path='courses/web-development/materials/web-development-7004/box-width-lab.html'
assert box_width_card['downloadFiles']==[box_width_path]
assert box_width_card['source']['url']==box_width_card['demo']['url']=='https://0xelitesystem.github.io/css-box-model-explorer/'
box_width_file=local(box_width_path)
box_width_raw=box_width_file.read_bytes()
assert len(box_width_raw)<10000 and hashlib.sha256(box_width_raw).hexdigest()=='d61a542cb1f81cee3d9f7171fb98d3a50fbfc067d05cd2b448a293eced4f5b78'
assert not re.search(br'<(?:iframe|object|embed|link|base)\b|\b(?:src|href)\s*=|innerHTML|new Function|\beval\s*\(|\bfetch\s*\(|XMLHttpRequest',box_width_raw,re.I)
direct_paths.add(box_width_file)
word_space_card=next(a for a in materials if a['id']=='pc-user-0208')
word_space_path='lesson-packs/pc-04/17/word-17-practice.docx'
assert word_space_card['downloadFiles']==[word_space_path]
assert word_space_card['source']['url']==word_space_card['demo']['url']=='https://urokdesk.ru/practice/tekstovye-dokumenty-7-klass/'
word_space_file=local(word_space_path)
assert hashlib.sha256(word_space_file.read_bytes()).hexdigest()=='e54742caa2dd59e3326b9113eb3bda2ae0bc113c975454dbb4719463491086b0'
firefly_card=next(a for a in materials if a['id']=='game-development-7108')
firefly_path='courses/game-development/materials/game-development-7108/firefly-steps.html'
assert firefly_card['downloadFiles']==[firefly_path]
assert firefly_card['source']['url']==firefly_card['demo']['url']=='https://ncase.me/fireflies/'
firefly_file=local(firefly_path)
firefly_raw=firefly_file.read_bytes()
assert len(firefly_raw)<9500 and hashlib.sha256(firefly_raw).hexdigest()=='b474f6d67d95f1396ddb3773c72e3f61aed04ed81478e4da845a4545f8cfd250'
assert not re.search(br'<(?:iframe|object|embed|link|base)\b|\b(?:src|href)\s*=|innerHTML|new Function|setInterval|setTimeout|\beval\s*\(|\bfetch\s*\(|XMLHttpRequest',firefly_raw,re.I)
direct_paths.add(firefly_file)
montage_card=next(a for a in materials if a['id']=='pc-user-0120')
montage_path='courses/pc-user/materials/pc-user-0120/montage-desk.html'
assert montage_card['downloadFiles']==[montage_path]
assert montage_card['source']['url']==montage_card['demo']['url']=='https://mentoraforge.com/free-resources/kids-academy/games/video-editing-basics/index.html'
montage_file=local(montage_path)
montage_raw=montage_file.read_bytes()
assert len(montage_raw)<12000 and hashlib.sha256(montage_raw).hexdigest()=='8daa21eb02890cb1daed189bc1e9b03d6aabb15099adaeb1a5f0140d343a41f7'
assert not re.search(br'<(?:iframe|object|embed|link|base)\b|\b(?:src|href)\s*=|innerHTML|new Function|\beval\s*\(|\bfetch\s*\(|XMLHttpRequest',montage_raw,re.I)
direct_paths.add(montage_file)
door_card=next(a for a in materials if a['id']=='unity-development-7118')
door_path='courses/unity-development/materials/unity-development-7118/plate-and-door.html'
door_sample=local(door_path)
door_raw=door_sample.read_bytes()
assert door_card['downloadFiles']==[door_path]
assert door_card['source']['url']=='https://learn.unity.com/learn/tutorial/video-2d-game-kit-walkthrough'
assert door_card['demo']['url']=='https://docs.unity.com/en-us/engine/6000.0/script-reference/unityengine/monobehaviour/ontriggerenter2d'
assert len(door_raw)<6500 and hashlib.sha256(door_raw).hexdigest()=='ac6bb6ffb9e682588355245ac108cb0e7708dcbe3d47b4ae4d3688cc7fe2a448'
assert not re.search(br'<(?:iframe|object|embed|link|base)\b|\b(?:src|href)\s*=|innerHTML|new Function|\beval\s*\(|\bfetch\s*\(|XMLHttpRequest',door_raw,re.I)
direct_paths.add(door_sample)
tab_order_card=next(a for a in materials if a['id']=='web-development-6106')
tab_order_path='courses/web-development/materials/web-development-6106/club-tab-order.html'
tab_order_sample=local(tab_order_path)
tab_order_raw=tab_order_sample.read_bytes()
assert tab_order_card['downloadFiles']==[tab_order_path]
assert tab_order_card['source']['url']==tab_order_card['demo']['url']=='https://fun.alevasquez.dev/tab-order'
assert len(tab_order_raw)<5500 and hashlib.sha256(tab_order_raw).hexdigest()=='adc257fc935daacdd1b19a11a08b8df33d8ff7f141042b0ba9c35f9380598927'
assert not re.search(br'<(?:iframe|object|embed|link|base)\b|\bsrc\s*=|href\s*=\s*["\'](?!#)|innerHTML|new Function|\beval\s*\(|\bfetch\s*\(|XMLHttpRequest',tab_order_raw,re.I)
direct_paths.add(tab_order_sample)
fair_card=next(a for a in materials if a['id']=='pc-user-0215')
fair_root='courses/pc-user/materials/pc-user-0215/'
fair_names=['school-fair-sort-starter.xlsx','school-fair-sort-example.xlsx']
fair_hashes=['79bd89e85f9a78ec1d62da6fd724eb7efb2150dd183a3ece484c35e07110e232','5ca2d3bdce4078f94ce46b58ae25e3c8f051cb611fac3412db981f38ad463061']
assert fair_card['downloadFiles']==[fair_root+n for n in fair_names]
assert fair_card['demo']['url']==fair_card['source']['url']=='https://witsy.io/practice/sort-filter'
for fair_name,fair_sha in zip(fair_names,fair_hashes,strict=True):
    f=local(fair_root+fair_name)
    assert f.stat().st_size<12000 and hashlib.sha256(f.read_bytes()).hexdigest()==fair_sha
    with ZipFile(f) as z:
        assert z.testzip() is None
        assert {'[Content_Types].xml','xl/workbook.xml','xl/tables/table1.xml'}<=set(z.namelist())
        assert b'autoFilter ref="B12:E22"' in z.read('xl/tables/table1.xml')
        assert not any(re.search(r'vba|externalLinks|connections|embeddings', name, re.I) for name in z.namelist())
    direct_paths.add(f)
reading_card=next(a for a in materials if a['id']=='pc-user-0110')
reading_root='courses/pc-user/materials/pc-user-0110/'
reading_names=['reading-table-starter.xlsx','reading-table-example.xlsx']
reading_hashes=['d9e16cf52502e99a20e9567f5ca515f40d1cf03b27c76b64fd4ab6428ab34598','53261ec93117421ea521303384199ed338814a03cca846a0791dd5f8d633e6ed']
assert reading_card['downloadFiles']==[reading_root+n for n in reading_names]
assert reading_card['demo']['url']==reading_card['source']['url']=='https://mentoraforge.com/free-resources/kids-academy/games/data-detective/index.html'
for i,(reading_name,reading_hash) in enumerate(zip(reading_names,reading_hashes,strict=True)):
    f=local(reading_root+reading_name)
    assert f.stat().st_size<10000 and hashlib.sha256(f.read_bytes()).hexdigest()==reading_hash
    with ZipFile(f) as z:
        assert z.testzip() is None
        assert {'[Content_Types].xml','xl/workbook.xml','xl/worksheets/sheet1.xml'}<=set(z.namelist())
        assert not any(re.search(r'vba|externalLinks|connections|embeddings', name, re.I) for name in z.namelist())
        ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
        root=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
        formulas={c.attrib['r']:c.find('m:f',ns).text for c in root.findall('.//m:c',ns) if c.find('m:f',ns) is not None}
        assert len(formulas)==(9 if i else 0)
        if i:
            assert formulas['D19']=='SUM(C8:C13)' and formulas['D22']=='COUNTIFS(C8:C13,">5")'
    direct_paths.add(f)
collision_card=next(a for a in materials if a['id']=='design-7209')
collision_root='courses/design/materials/design-7209/'
collision_names=['collision-shape-starter.blend', 'collision-shape-example.blend']
collision_hashes=['ce0e961a9c9a72951bd8d75e13116d28152ef1ee0f1996b479315d648b2339da', 'a75c7854b6a0870ac3c3b39a2868ed6ef9f203adcd65abe673c6d212c8c1255e']
assert collision_card['downloadFiles']==[collision_root+n for n in collision_names]
assert collision_card['source']['url']=='https://docs.blender.org/manual/ru/4.5/physics/rigid_body/properties/collisions.html'
assert collision_card['lessonIds']==['design-drive-1vecwh2-em9CxDQ51x8iDmRi3zlUC6j-6']
for collision_name,collision_sha in zip(collision_names,collision_hashes,strict=True):
    f=local(collision_root+collision_name)
    raw=f.read_bytes()
    assert len(raw)<125000 and hashlib.sha256(raw).hexdigest()==collision_sha
    assert raw[:4]==bytes.fromhex('28b52ffd')
    direct_paths.add(f)
pong=next(a for a in materials if a['id']=='game-development-7203')
pong_root='courses/game-development/materials/game-development-7203/'
pong_names=['paddle-bounce-starter.sb3', 'paddle-bounce-example.sb3']
pong_hashes=['ecfff1a27b7fe5a00af7d76e604d7f6c07b685fed6f97358271dd4b8fa2249fb', '0afa83319bd0b49a8f04cd90bafea61be71fbdf8be0c14e32832892b9cefdd7b']
assert pong['downloadFiles']==[pong_root+n for n in pong_names]
assert pong['source']['url']=='https://scratch.mit.edu/help/studio/tips/howto/pgametip7/'
assert len(pong['lessonIds'])==4
for pong_name,pong_sha in zip(pong_names,pong_hashes,strict=True):
    f=local(pong_root+pong_name)
    assert f.stat().st_size<8000 and hashlib.sha256(f.read_bytes()).hexdigest()==pong_sha
    with ZipFile(f) as z:
        assert len(z.namelist())==3 and z.testzip() is None
        project=json.loads(z.read('project.json'))
        assert len(project['targets'])==2 and project['extensions']==[]
        assert all(not target['sounds'] for target in project['targets'])
        costumes=[costume['md5ext'] for target in project['targets'] for costume in target['costumes']]
        assert set(z.namelist())=={'project.json',*costumes}
        for filename in costumes:
            raw=z.read(filename)
            assert hashlib.md5(raw).hexdigest()+'.svg'==filename
            tree=ET.fromstring(raw)
            assert tree.tag.endswith('svg')
            assert all(node.tag.rsplit('}',1)[-1] in ['svg','rect','path','g','text','circle'] for node in tree.iter())
    direct_paths.add(f)
event_card=next(a for a in materials if a['id']=='web-development-6205')
event_root='courses/web-development/materials/web-development-6205/'
event_names=['workshop-light-starter.html', 'workshop-light-example.html']
event_h=['b4703c7dd08fe79cf50e5c7a5c88ba8d5d8698d12af5f217950c7ea9dc8ca44c', '08fce5b8fccf7bdb2a5e3467997302ff4a29c0d744a2b1971d6bf214e3b09b86']
assert event_card['downloadFiles']==[event_root+n for n in event_names]
assert event_card['demo']['url']=='https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Scripting/Test_your_skills/Events'
for event_name,event_sha in zip(event_names,event_h,strict=True):
    event_html=local(event_root+event_name)
    event_data=event_html.read_bytes()
    assert hashlib.sha256(event_data).hexdigest()==event_sha
    assert len(event_data)<6500 and event_data.count(b'<script>')==1
    assert not re.search(br'<(?:iframe|object|embed|link|base)\b|\b(?:src|href)\s*=|innerHTML|new Function|\beval\s*\(|\bfetch\s*\(|XMLHttpRequest',event_data,re.I)
    direct_paths.add(event_html)
tile_card=next(a for a in materials if a['id']=='unity-development-7114')
tile_path='courses/unity-development/materials/unity-development-7114/two-tile-routes.html'
tile_html=local(tile_path)
assert tile_card['downloadFiles']==[tile_path]
assert tile_card['demo']['url']=='https://www.redblobgames.com/grids/hexagons/'
tile_data=tile_html.read_bytes()
assert hashlib.sha256(tile_data).hexdigest()=='9c45658452498671007555317100d7d439469a8703dad4ef093a62ac6a7e7fe0'
assert len(tile_data)<8000 and tile_data.count(b'<script>')==1
assert not re.search(br'<(?:iframe|object|embed|link|base)\b|\b(?:src|href)\s*=|innerHTML|new Function|\beval\s*\(|\bfetch\s*\(|XMLHttpRequest',tile_data,re.I)
direct_paths.add(tile_html)
contrast_card=next(a for a in materials if a['id']=='design-7202')
contrast_root='courses/design/materials/design-7202/'
contrast_assets=['planetarium-contrast-starter.svg','planetarium-contrast-example.svg','planetarium-contrast.zip']
assert contrast_card['downloadFiles']==[contrast_root+n for n in contrast_assets]
assert contrast_card['demo']['url']=='https://webaim.org/resources/contrastchecker/'
contrast_files=[local(contrast_root+n) for n in contrast_assets]
for f,color in zip(contrast_files[:2],('#54799E','#4D7093'),strict=True):
    data=f.read_bytes()
    assert len(data)<3000 and not re.search(br'<(?:script|image|foreignObject)\b|url\(|\bhref\s*=',data,re.I)
    doc=ET.fromstring(data)
    assert doc.attrib['viewBox']=='0 0 640 360'
    assert [n.attrib.get('fill') for n in doc.iter() if n.attrib.get('id')=='lesson-note']==[color]
    assert sum(n.attrib.get('fill')=='#EBF4FC' for n in doc.iter())==1
    direct_paths.add(f)
with ZipFile(contrast_files[2]) as z:
    assert z.namelist()==contrast_assets[:2]+['README.txt'] and z.testzip() is None
    for f in contrast_files[:2]: assert z.read(f.name)==f.read_bytes()
    check_text('README.txt',z.read('README.txt'))
pack_archives.add(contrast_files[2])
public.update(direct_paths)
pack_archives.add(local('lesson-packs/game-05/25/gamelab.zip'))  # Exact validated extract above.
assert archives|pack_archives==set(p.rglob('*.zip'))
assert set(p.rglob('demo.py'))=={local(a['demo']['path']) for a in materials if a['id'] in demos}
for f in p.rglob('*'):
    assert not f.is_symlink() and not forbidden(f),f
    if not f.is_file(): continue
    if f in direct_paths: continue
    assert f.suffix in ('.json','.md','.py','.png','.svg','.zip','.gif','.wav','.mp4','.xml','.csv','.txt'), f
    assert f.relative_to(p).parts[0] in ('data','licenses','courses','assets','lesson-packs')
    if f.parent==p/'data': assert f.stem in ('courses','categories','lessons','materials')
    if f in pack_archives: continue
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
                    local(str(f.parent.relative_to(p)/unquote(url.split('#')[0],errors='strict')))
unlisted={f for f in p.rglob('*') if f.is_file()}-public
assert not unlisted, f'Files not in public catalog or project downloads: {unlisted}'
approved=json.loads(Path('src/runner/approved.json').read_text())
assert all(demos[k]==v for k,v in approved.items()),'Changed demo requires a new browser test'
py=[m for m in materials if m['courseId']=='python']
assert len(py)>=145 and len(archives)>=45 and sum(bool(m.get('taskPath')) for m in py)>=76
if '--dist' in sys.argv:
    dist=Path('dist')
    html=(dist/'index.html').read_text('utf8')
    assert '<link rel="icon" type="image/svg+xml" href="./favicon.svg">' in html, 'Incorrect favicon link for GitHub Pages'
    favicon=dist/'favicon.svg'
    assert favicon.read_bytes()==Path('src/favicon.svg').read_bytes(), 'Favicon was not copied into build'
    svg=ET.parse(favicon).getroot()
    header=ET.fromstring(re.search(r'<svg class="brand-sign" .*?</svg>',html).group())
    assert svg.tag=='{http://www.w3.org/2000/svg}svg' and svg.get('viewBox')==header.get('viewBox')
    assert len(svg)==len(header)==2 and all(path.tag.endswith('}path') for path in svg)
    assert [path.get('d') for path in svg]==[path.get('d') for path in header], 'Favicon differs from brand mark'
    assert svg[0].get('fill')=='#20242c' and svg[1].get('stroke')=='#fff', 'Incorrect favicon colors'
    for f in dist.rglob('*'):
        assert not forbidden(f) and not f.is_symlink(),f
        if not f.is_file(): continue
        src=p/f.relative_to(dist)
        if src.exists():
            if src == p/'data/materials.json' and (managed_ids:=set(json.loads(Path('src/sheet-config.json').read_text('utf8')).get('managedResourceIds',[]))):
                assert json.loads(f.read_text('utf8'))==[m for m in materials if m['id'] not in managed_ids], 'Managed cards were not excluded from publication'
            else:
                assert src.read_bytes()==f.read_bytes()
            continue
        assert f.relative_to(dist).parts[0] in ('index.html','favicon.svg','app','vendor','.nojekyll'),f
        if f.suffix not in ('.wasm','.woff2','.zip'):
            check_text(f.name,f.read_bytes())
    for f in p.rglob('*'):
        if f.is_file(): assert (dist/f.relative_to(p)).is_file()
if pack_counts:
    print('Lesson packs:',dict(pack_counts))
print(f'OK · {len(materials)} materials · {len(lessons)} lessons · {len(categories)} categories · {len(archives)} projects · {len(approved)}/{len(demos)} approved demos')
