"""Generate and validate the original worksheets for the PC course."""
from pathlib import Path,PurePosixPath
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import csv,io,json,re,sys

def nums(block):
    assert 1<=block<=12,block
    return range(5*block-4,min(57,5*block)+1)

def read_program():
    snapshot=json.loads(Path('src/pc-folder-fallback.json').read_text('utf-8'))['csv']
    result={}
    for row in csv.DictReader(io.StringIO(snapshot)):
        if row['Курс']=='Уверенный пользователь ПК' and row['Раздел']=='Папка урока':
            url=row['Ссылка на материал']
            mid=re.fullmatch(r'https://drive.google.com/drive/folders/([\w-]{15,100})(?:\?resourcekey=[\w-]+)?',url)
            assert mid,url
            n=int(row['Урок'])
            assert n not in result
            result[n]=(row['Название'],'pc-user-drive-'+mid[1])
    assert set(result)==set(range(1,58))
    return result

def validate_orbit_png(data):
    assert 33<len(data)<20000
    assert data[:16]==bytes.fromhex('89504e470d0a1a0a0000000d49484452')
    assert data[16:24]==bytes.fromhex('000000b4000000b4')
    assert data[-12:]==bytes.fromhex('0000000049454e44ae426082')

def clean(v):
    assert isinstance(v,str) and v.strip() and '\x00' not in v
    return v.strip()

def okpath(path):
    p=PurePosixPath(path)
    return not p.is_absolute() and '..' not in p.parts and '\\' not in path and all(
        ch.isalnum() or ch in ' ._-/()–—' for ch in path)

def attachments(data):
    ans={}
    for path,text in data.get('files',{}).items():
        assert okpath(path) and len(PurePosixPath(path).parts)>=2
        assert path.split('/')[0] in ('starter','solution')
        assert PurePosixPath(path).suffix.lower() in {'.txt','.md','.csv','.tsv','.html','.css','.js','.json','.svg','.py','.lua','.luau','.cs','.xml','.yaml','.yml','.srt'}
        ans[path]=clean(text)+'\n'
    return ans

def exercise(e,j=None):
    assert {'title','task','check','solution'}<=set(e)
    title=clean(e['title'])
    assert '\n' not in title and len(title)<=140
    number=f'{j:02}. ' if j else ''
    return {'title':number+title,'body':clean(e['task'])+'\n\n**Как проверить:** '+clean(e['check']),
            'solution':clean(e['solution']),'solutionLanguage':'plaintext'}

def writezip(path,files):
    with ZipFile(path,'w') as z:
        for name,value in files.items():
            entry=ZipInfo(name)
            entry.compress_type=ZIP_DEFLATED
            z.writestr(entry,value.encode('utf-8'))

def writeblock(block,drafts,public,program=None,positions=None,prefix='pc'):
    program=read_program() if program is None else program
    name=f'{prefix}-{block:02}'
    packs={}
    for n in (nums(block) if positions is None else positions):
        d=json.loads((drafts/f'{n:02}.json' if (drafts/f'{n:02}.json').exists() else drafts/f'{n}.json').read_text('utf-8'))
        assert int(d['number'])==n
        title,route=program[n]
        root=f'lesson-packs/{name}/{n:02}/'
        out=public/root
        out.mkdir(parents=True,exist_ok=True)
        setup=clean(d['intro'])
        provenance=clean(d['sourceNote'])
        chapter=f'{n:02}. {title}' if prefix=='pc' else title
        files=attachments(d)
        starter={p[8:]:v for p,v in files.items() if p.startswith('starter/')}
        project_files={p[9:]:v for p,v in files.items() if p.startswith('solution/')}
        group={}
        for key,label,short,count in [('tasks','Практические задания','tasks',8),('extra','Дополнительные задания','extras',4)]:
            data=d[key]
            assert len(data)==count,(n,key,len(data))
            cards=[exercise(x,j) for j,x in enumerate(data,1)]
            intro=setup+'\n\n**Основа:** '+provenance
            task=f'# {chapter} · {label}\n\n{intro}\n\n'+'\n\n'.join(f'## {x["title"]}\n\n{x["body"]}' for x in cards)+'\n'
            (out/f'{short}.md').write_text(task,'utf-8')
            solutions={'README.md':f'# {chapter} · {label}\n\nРешения пронумерованы как задания. Сначала выполни задание самостоятельно.\n'}
            solutions.update({f'{j:02}-Решение.md':f'# {x["title"]}\n\n{x["solution"]}\n' for j,x in enumerate(cards,1)})
            writezip(out/f'{short}-solutions.zip',solutions)
            group[key]={'taskTitle':label,'taskPath':root+short+'.md','solutionPath':root+short+'-solutions.zip','intro':intro,'exercises':cards}
        project=exercise(d['project'])
        project['body']=f'**Перед началом:** {setup}\n\n'+project['body']
        (out/'project.md').write_text(f'# {project["title"]}\n\n{project["body"]}\n','utf-8')
        writezip(out/'project-solutions.zip',{'README.md':f'# {project["title"]}\n\n{project["solution"]}\n',**{f'solution/{k}':v for k,v in project_files.items()}})
        project.update(taskPath=root+'project.md',projectPath=root+'project-solutions.zip')
        if starter:
            writezip(out/'project-starter.zip',{'README.md':f'# {project["title"]} — стартовый комплект\n\nРаспакуй папку. Решений в комплекте нет.\n',**{f'starter/{k}':v for k,v in starter.items()}})
            project['starterPath']=root+'project-starter.zip'
        group['projects']=[project]
        packs[route]=group
    (public/'lesson-packs'/f'{name}.json').write_text(json.dumps({'lessons':packs},ensure_ascii=False,indent=2)+'\n','utf-8')

def validate_scratch_sample(data,check_text,flavor='robot'):
    # Validate just the explicitly listed teaching projects without executing them.
    flavors={'dispatch':(2,2,set()),
             'lunar':(3,3,{'sensing_keypressed','sensing_keyoptions','sensing_of','sensing_of_object_menu','motion_changeyby','control_repeat','control_forever','control_wait_until','control_stop','operator_not'}),
             'polar':(4,7,{'looks_switchbackdropto','looks_backdrops','looks_switchcostumeto','looks_costume','control_wait','event_broadcast','event_whenbroadcastreceived','looks_show','looks_hide'}),
             'weather':(2,2,set()),
             'robot':(4,4,set()),
             'river':(3,3,{'motion_glidesecstoxy'}),
             'night':(2,4,{'looks_switchbackdropto','looks_backdrops','looks_switchcostumeto','looks_costume','control_wait'})}
    targets,asset_count,add=flavors[flavor]
    assert len(data) < 40000
    simple={'event_whenflagclicked','event_whenkeypressed','event_whenthisspriteclicked',
            'motion_gotoxy','motion_changexby','motion_xposition','data_setvariableto',
            'data_changevariableby','control_if','control_if_else','operator_and',
            'operator_gt','operator_equals','looks_say'} | add
    with ZipFile(io.BytesIO(data)) as z:
        names=z.namelist()
        assert len(names)==asset_count+1 and len(set(names))==len(names) and 'project.json' in names
        assert all(x.file_size < 50000 for x in z.infolist()) and z.testzip() is None
        doc=json.loads(z.read('project.json'))
        assert doc.get('extensions')==[] and len(doc['targets'])==targets and (flavor in ('robot','weather','lunar') or not doc.get('monitors'))
        if flavor=='lunar':
            stage,rover,barrier=doc['targets']
            assert stage['isStage'] and not any(t['isStage'] for t in (rover,barrier))
            assert [t['name'] for t in (rover,barrier)]==['Ровер','Барьер']
            assert stage['variables']=={'lunar-score':['Очки',0]}
            assert len(doc['monitors'])==1 and doc['monitors'][0]['params']=={'VARIABLE':'Очки'}
            assert doc['monitors'][0]['opcode']=='data_variable' and doc['monitors'][0]['id']=='lunar-score'
            assert (rover['x'],rover['y'],barrier['x'])==(-110,-60,180)
            assert all(not t['sounds'] and not t['broadcasts'] for t in doc['targets'])
            rb=list(rover['blocks'].values()); bb=list(barrier['blocks'].values())
            assert not set(rover['blocks']) & set(barrier['blocks'])
            assert [v['inputs']['DY'] for v in rb if v['opcode']=='motion_changeyby']==[[1,[4,'7']],[1,[4,'-7']]]
            assert [v['fields']['KEY_OPTION'] for v in rb if v['opcode']=='sensing_keyoptions']==[['space',None]]*2
            assert [v['inputs']['DX'] for v in bb if v['opcode']=='motion_changexby']==[[1,[4,'-5']]]
            assert [v['fields']['STOP_OPTION'] for v in bb if v['opcode']=='control_stop']==[['all',None]]
            assert {v['opcode'] for v in bb}>={'data_setvariableto','data_changevariableby','event_whenflagclicked'}
        if flavor=='polar':
            stage,button,antenna,note=doc['targets']
            assert stage['isStage'] and not any(t['isStage'] for t in (button,antenna,note))
            assert [t['name'] for t in (button,antenna,note)]==['Открыть','Антенна','Записка']
            assert stage['broadcasts']=={'open-polar':'открыть'}
            assert [len(t['costumes']) for t in doc['targets']]==[2,1,3,1]
            assert button['blocks']['go']['inputs']=={'BROADCAST_INPUT':[1,[11,'открыть','open-polar']]}
            for t in (stage,antenna,note):
                assert t['blocks']['open']['fields']=={'BROADCAST_OPTION':['открыть','open-polar']}
            for i in ('1','2'):
                assert antenna['blocks']['wait'+i]['inputs']=={'DURATION':[1,[4,'0.5']]}
            assert note['blocks']['say']['inputs']=={'MESSAGE':[1,[10,'Связь есть']]}
        if flavor=='weather':
            assert len(doc['monitors'])==1 and doc['monitors'][0]['opcode']=='data_variable'
        costumes=[]
        for t in doc['targets']:
            assert not t['sounds']
            assert all(v.get('opcode') in simple for v in t['blocks'].values())
            costumes.extend(t['costumes'])
        assets={c['md5ext'] for c in costumes}
        assert set(names)=={'project.json'}|assets and len(assets)==asset_count
        check_text('project.json',z.read('project.json'))
        for name in assets:
            assert re.fullmatch(r'[0-9a-f]{32}\.svg',name)
            check_text(name,z.read(name))

def validate_paint_png(name,data):
    import hashlib
    from scratch_sensor import png_size
    exact={
      "00-lighthouse-starter.png":"6a736053babb9007b3327c261f3f999811418ca788e82598a89f894586300a20",
      "01-off.png":"e7e9d86af64c4a57cbe4f3977f7770130ff019341f767948e3c13b22b7be5a3b",
      "02-on.png":"8653b6c878ccd82f0f4fc5726feb4fbce1ee6dad1b67813c88be8cc8992e7283",
      "03-flash.png":"9f68cb82d80b7aae84005ac52d726b12ce6c4d3b728a6858cd77e3e2f7f1b103",
    }
    png_size(data,320,240)
    assert data[24:29]==bytes([8,2,0,0,0]) and hashlib.sha256(data).hexdigest()==exact[name]

def validate_pc(manifest,public,pack_file,check_text,counts,archives,program=None,positions=None):
    program=read_program() if program is None else program
    block=int(manifest.stem.rsplit('-',1)[1])
    positions=nums(block) if positions is None else positions
    public.add(manifest)
    doc=json.loads(manifest.read_text('utf-8'))
    assert list(doc)==['lessons']
    assert list(doc['lessons'])==[program[n][1] for n in positions],manifest
    for n,lesson in zip(positions,doc['lessons'].values()):
        assert set(lesson)=={'tasks','extra','projects'},n
        root=f'lesson-packs/{manifest.stem}/{n:02}/'
        titles=set()
        def card(card):
            assert set(card)>={'title','body','solution','solutionLanguage'}
            t=clean(re.sub(r'^\d+\.\s+','',card['title'])).casefold()
            assert t not in titles,(n,t)
            titles.add(t)
            assert '**Как проверить:**' in card['body'] and len(clean(card['body']))>=80 and len(clean(card['solution']))>=45,(n,t)
            assert card['solutionLanguage']=='plaintext'
        def bundle(path):
            expected=pack_file(root+path,'.zip')
            archives.add(expected)
            z=ZipFile(expected)
            assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
            if manifest.stem=='design-02' and n in (9,10) and path=='project-solutions.zip':
                from design_storyboard_pack import validate_archive
                validate_archive(n,z,check_text)
                return z
            if manifest.stem=='design-02' and n==8 and path=='project-solutions.zip':
                from cassette_pack import validate_archive
                validate_archive(z,check_text)
                return z
            folder=f'{manifest.stem}/{n:02}'
            if folder in ('design-04/16','design-04/18','design-04/20') and path=='project-solutions.zip':
                from design_native_fill import validate_archive
                validate_archive(folder,z,check_text)
                return z
            if folder in ('design-03/11','design-03/12','design-03/13') and path=='project-solutions.zip':
                from design_powerpoint_pack import validate_archive
                validate_archive(folder,z,check_text)
                return z
            if folder in ('design-03/14','design-03/15','design-04/17') and path=='project-solutions.zip':
                from design_photoshop_pack import validate_archive
                validate_archive(folder,z,check_text)
                return z
            if manifest.stem=='design-04' and n==19 and path=='project-solutions.zip':
                from maple_pack import validate_archive
                validate_archive(z,check_text)
                return z
            if manifest.stem=='design-05' and n in (22,23) and path=='project-solutions.zip':
                from design_voxel_pack import validate_archive
                validate_archive(f'{manifest.stem}/{n:02}',z,check_text)
                return z
            if (manifest.stem,n) in (('game-08',39),('game-08',40),('game-09',41),('game-09',42)) and path=='project-solutions.zip':
                from roblox_intro_pack import validate_archive
                validate_archive(n,z,check_text)
                return z
            if (manifest.stem,n) in (('game-09',43),('game-10',46),('game-10',47),('game-10',48)) and path=='project-solutions.zip':
                from game_production_pack import validate_archive
                validate_archive(n,z,check_text)
                return z
            if (manifest.stem,n) in (('game-10',49),('game-10',50),('game-11',51),('game-11',52),('game-11',53)) and path=='project-solutions.zip':
                from game_story_pack import validate_archive
                validate_archive(n,z,check_text)
                return z
            if (manifest.stem,n) in (('game-11',54),('game-11',55),('game-12',56),('game-12',57),('game-12',58)) and path=='project-solutions.zip':
                from game_beacon_greenhouse_pack import validate_archive
                validate_archive(n,z,check_text)
                return z
            if (manifest.stem,n) in (('game-12', 59), ('game-12', 60), ('game-13', 61), ('game-13', 62), ('game-13', 63)) and path=='project-solutions.zip':
                from game_archive_pack import validate_archive
                validate_archive(n,z,check_text)
                return z
            if (manifest.stem,n) in (('pc-02',6),('pc-08',36)) and path=='project-solutions.zip':
                from pc_navigation_badge_pack import validate_archive
                validate_archive(n,z,check_text)
                return z
            if (manifest.stem,n) in (('pc-02',8),('pc-09',41)) and path=='project-solutions.zip':
                from pc_museum_paper_pack import validate_archive
                validate_archive(n,z,check_text)
                return z
            if manifest.stem=='pc-10' and n==50 and path=='project-solutions.zip':
                from pc_museum_floor import validate_archive
                validate_archive(z,check_text)
                return z
            if manifest.stem=='pc-10' and n==49 and path=='project-solutions.zip':
                from pc_island_plan import validate_archive
                validate_archive(z,check_text)
                return z
            if (manifest.stem,n) in (('pc-09',43),('pc-09',44),('pc-12',57)) and path=='project-solutions.zip':
                from pc_exhibit_pack import validate_archive
                validate_archive(n,z,check_text)
                return z
            if manifest.stem=='game-04' and n in (18,19,20) and path=='project-solutions.zip':
                from game_grid_chat_pack import validate_archive
                validate_archive(n,z,check_text)
                return z
            if (manifest.stem,n) in (('game-05', 25), ('game-06', 26), ('game-06', 27), ('game-06', 28)) and path=='project-solutions.zip':
                from game_tester_pack import validate_archive
                validate_archive(n,z,check_text)
                return z
            if (manifest.stem,n) in (('game-02', 7), ('game-02', 10), ('game-03', 11), ('game-03', 12)) and path=='project-solutions.zip':
                from game_paper_pack import validate_archive
                validate_archive(n,z,check_text)
                return z
            if (manifest.stem,n) in (('game-13', 64), ('game-13', 65), ('game-14', 66), ('game-14', 67)) and path=='project-solutions.zip':
                from game_masterclass_pack import validate_archive
                validate_archive(n,z,check_text)
                return z
            if (manifest.stem,n) in (('game-07', 32), ('game-07', 33), ('game-07', 34), ('game-07', 35)) and path=='project-solutions.zip':
                from game_algorithm_print_pack import validate_archive
                validate_archive(n,z,check_text)
                return z
            if (manifest.stem,n) in (('game-08', 36), ('game-08', 37), ('game-08', 38)) and path=='project-solutions.zip':
                from game_reasoning_print_pack import validate_archive
                validate_archive(n,z,check_text)
                return z
            if manifest.stem=='game-05' and n in (21,22,23,24) and path=='project-solutions.zip':
                from minecraft_plan_pack import validate_archive
                validate_archive(n,z,check_text)
                return z
            if manifest.stem=='game-04' and n in (16,17) and path=='project-solutions.zip':
                from game_voxel_pack import validate_archive
                validate_archive(n,z,check_text)
                return z
            if manifest.stem=='game-03' and n in (13,14) and path=='project-solutions.zip':
                from scratch_routes_pack import validate_archive
                validate_archive(n,z,check_text)
                return z
            if manifest.stem=='design-07' and n in (31,32,33,34,35) and path=='project-solutions.zip':
                from design_brand_pack import validate_archive
                validate_archive(n,z,check_text)
                return z
            if manifest.stem=='design-06' and n in (28,29,30) and path=='project-solutions.zip':
                from design_tilda_pack import validate_archive
                validate_archive(f'{manifest.stem}/{n:02}',z,check_text)
                return z
            if (manifest.stem,n)==('design-06',27) and path=='project-solutions.zip':
                from blender_kinetic_pack import validate_archive
                validate_archive(z,check_text)
                return z
            if (manifest.stem,n) in (('design-05',25),('design-06',26)) and path=='project-solutions.zip':
                from blender_panel_pack import validate_archive
                validate_archive(f'{manifest.stem}/{n:02}',z,check_text)
                return z
            if (manifest.stem,n) in (('pc-05',21),('pc-11',51),('pc-11',52)) and path=='project-solutions.zip':
                from pc_native_visual_pack import validate_archive
                validate_archive(f'{manifest.stem}/{n:02}',z,check_text)
                return z
            if (manifest.stem,n) in (('pc-03',11),('pc-03',12),('pc-03',13),('pc-03',14)) and path=='project-solutions.zip':
                from pc_voxel_scratch_pack import validate_archive
                validate_archive(f'{manifest.stem}/{n:02}',z,check_text)
                return z
            if (manifest.stem,n) in (('pc-03',15),('pc-04',16),('pc-05',24),('pc-06',26)) and path=='project-solutions.zip':
                from pc_offline_activities_pack import validate_archive
                validate_archive(f'{manifest.stem}/{n:02}',z,check_text)
                return z
            if manifest.stem=='pc-06' and n in (27,28) and path=='project-solutions.zip':
                sample=f'excel-{n}-solved.xlsx'
                assert set(z.namelist())=={'README.md',sample}
                check_text('README.md',z.read('README.md'))
                original=manifest.parent/'pc-06'/str(n)/sample
                assert z.read(sample)==original.read_bytes()
                return z
            if manifest.stem=='pc-12' and n==56 and path in ('project-starter.zip','project-solutions.zip'):
                starter=path=='project-starter.zip'
                sample=f"workshop-{'starter' if starter else 'example'}.xlsx"
                member=('starter/' if starter else 'solution/')+sample
                companion='starter/workshop.csv' if starter else 'solution/Проверочные-сценарии.txt'
                assert set(z.namelist())=={'README.md',companion,member}
                for name in ('README.md',companion):check_text(name,z.read(name))
                data=z.read(member)
                assert data==(manifest.parent/'pc-12'/'56'/sample).read_bytes()
                with ZipFile(io.BytesIO(data)) as book:
                    assert book.testzip() is None
                    assert {'[Content_Types].xml','xl/workbook.xml','xl/worksheets/sheet1.xml'} <= set(book.namelist())
                    assert 'macroEnabled' not in book.read('[Content_Types].xml').decode()
                return z
            if (manifest.stem,n) in (('pc-06',29),('pc-06',30),('pc-11',55)) and path=='project-solutions.zip':
                from pc_native_17_30_pack import validate_archive
                validate_archive(f'{manifest.stem}/{n:02}',z,check_text)
                return z
            if manifest.stem=='pc-05' and n==22 and path=='project-solutions.zip':
                samples={
                    'Файл на сдачу — заготовка.pptx':'pc-22-starter.pptx',
                    'Файл на сдачу — готовый пример.pptx':'pc-22-example.pptx',
                }
                assert sorted(z.namelist())==sorted({'README.md', *samples})
                check_text('README.md',z.read('README.md'))
                for name,sample in samples.items():
                    data=z.read(name)
                    assert data==(manifest.parent/'pc-05'/'22'/sample).read_bytes()
                    with ZipFile(io.BytesIO(data)) as deck:
                        assert deck.testzip() is None
                        assert {'[Content_Types].xml','ppt/presentation.xml'} <= set(deck.namelist())
                        assert all(f'ppt/slides/slide{i}.xml' in deck.namelist() for i in range(1,9))
                        assert not any(member.endswith('vbaProject.bin') for member in deck.namelist())
                return z
            if (manifest.stem,n) in (('pc-04',20),('pc-05',23)) and path=='project-solutions.zip':
                from pc_native_20_23_pack import validate_archive
                validate_archive(f'{manifest.stem}/{n:02}',z,check_text)
                return z
            if manifest.stem=='design-05' and n==24 and path=='project-solutions.zip':
                from blender_signal_pack import validate_archive
                validate_archive(z,check_text)
                return z
            if manifest.stem=='design-05' and n==21 and path=='project-solutions.zip':
                from sticker_pack import validate_archive
                validate_archive(z,check_text)
                return z
            for name in z.namelist():
                assert okpath(name)
                data=z.read(name)
                approved={
                    ('game-03',15,'solution/Поездка-робота.sb3'):'robot',
                    ('game-01',2,'solution/dispatch-panel.sb3'):'dispatch',
                    ('game-02',8,'solution/lunar-jump.sb3'):'lunar',
                    ('game-02',9,'solution/polar-station.sb3'):'polar',
                    ('game-02',6,'solution/weather-tag-sorter.sb3'):'weather',
                    ('game-01',3,'solution/river-crossing.sb3'):'river',
                    ('game-01',4,'solution/night-station.sb3'):'night',
                }
                flavor=approved.get((manifest.stem,n,name)) if path=='project-solutions.zip' else None
                if flavor:validate_scratch_sample(data,check_text,flavor)
                elif manifest.stem=='game-01' and n==5 and path=='project-solutions.zip' and name.startswith('solution/'):
                    from scratch_sensor import png_size,validate_sensor
                    normalized=name.removeprefix('solution/')
                    if normalized=='signal-sensor.sb3':validate_sensor(data,check_text)
                    else:
                        assert normalized in {'signal-base.png','signal-frames.png',*(f'frame-{i}.png' for i in range(4))}
                        png_size(data,96 if normalized=='signal-frames.png' else 24,24)
                elif manifest.stem=='pc-01' and n==5 and name.endswith('.png'):
                    allowed={
                      'project-starter.zip':{'starter/00-lighthouse-starter.png'},
                      'project-solutions.zip':{'solution/01-off.png','solution/02-on.png','solution/03-flash.png'},
                    }
                    assert name in allowed.get(path,set())
                    validate_paint_png(name.split('/')[-1],data)
                elif manifest.stem=='pc-07' and n in (33,34,35) and path=='project-solutions.zip' and name.startswith(('solution/paper-bird-','solution/window-','solution/lighthouse')):
                    from pc_visual import validate_layered_file
                    validate_layered_file(name.removeprefix('solution/'),data)
                elif manifest.stem=='design-02' and n==7 and path=='project-solutions.zip' and name=='solution/orbit-example.png':
                    validate_orbit_png(data)
                else:check_text(name,data)
            return z
        for key,short,count in [('tasks','tasks',8),('extra','extras',4)]:
            g=lesson[key]
            assert g['taskPath']==root+short+'.md' and g['solutionPath']==root+short+'-solutions.zip'
            text=pack_file(g['taskPath'],'.md').read_text('utf-8')
            assert len(g['exercises'])==count and clean(g['intro']) in text
            with bundle(short+'-solutions.zip') as z:
                assert len(z.namelist())==count+1
                for j,e in enumerate(g['exercises'],1):
                    card(e)
                    assert e['body'] in text and e['solution'] in z.read(f'{j:02}-Решение.md').decode('utf-8')
            counts['exercises']+=count
        assert len(lesson['projects'])==1
        project=lesson['projects'][0]
        card(project)
        assert project['taskPath']==root+'project.md' and project['projectPath']==root+'project-solutions.zip'
        assert project['body'] in pack_file(project['taskPath'],'.md').read_text('utf-8')
        with bundle('project-solutions.zip') as z:
            assert project['solution'] in z.read('README.md').decode('utf-8')
        if 'starterPath' in project:
            assert project['starterPath']==root+'project-starter.zip'
            with bundle('project-starter.zip') as z: assert len(z.namelist())>=2
        counts['lessons']+=1
        counts['projects']+=1

if __name__=='__main__':
    writeblock(int(sys.argv[1]),Path(sys.argv[2]),Path('public-content'))
