"""Run only reviewed Python solutions, in disposable working folders."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import wave

base = Path('public-content')
catalog = json.loads((base/'data/materials.json').read_text('utf8'))
smoke = {*range(101,110), 148, 149, 150, 152}
inputs = {122:'A\nA\nB\nA\n',123:'3524\n',125:'38 2 2\n',126:'7\n5 9 2\n'}
interactive = {
    21: ('1000 3\n12 4\n12 0\nq\n', ['333 коп.', '3 коп.', 'Проверьте данные']),
    22: ('470\n497\n540\n541\nq\n', ['10\n','13\n','0\n','рейсов нет']),
    101: ('\n\nп\nq\n',['Счёт:']),
    102: ('2\n6\nq\n',['Победители:']),
    103: ('журнал\nвитрина\nлев\nитог\nлев\nн\n',['Дело раскрыто']),
    104: ('еда\nсон\nигра\n'*2+'еда\nн\n',['Семь дней пройдены']),
    105: ('ручей\nсобрать\nхолм\nсобрать\nлуг\nсобрать\nдомик\nн\n',['Гербарий собран']),
    106: ('2024 2\n29 тест\n\nq\n',['29: тест']),
    107: ('13\nвода\n12\n',['Осталось ошибок: 0']),
    108: ('97\n36\nq\n',['[1, 97] простое','не простое']),
    109: ('2 6 4 7\nq\n',['21/36']),
    149: ('/day пн\n/day ср\n/quit\n',['Python 16:00','Доступны пн и вт']),
    152: ('start\ntick\nstop\ntick\nreset\n',['stop 1','reset 0'])
}

def run(folder, args, data):
    result = subprocess.run([sys.executable, '-IB', 'solution.py', *args], cwd=folder,
        input=data, capture_output=True, text=True, timeout=30,
        env={'HOME':str(folder), 'TMPDIR':str(folder), 'LANG':'C.UTF-8', 'PATH':os.defpath})
    assert result.returncode == 0, result.stderr[-500:]
    return result.stdout

def verify(m, folder, number):
    args = ['--smoke'] if number in smoke else ['--apply'] if number == 139 else []
    output = run(folder, args, inputs.get(number,''))
    preview = m['preview']
    if number == 128:  # Bytecode depends on the interpreter version
        assert all('Результат: '+v in output for v in ('11','20'))
    elif number == 136:
        assert output.count('Ошибка меньше 1e-6') == 2
    elif preview['type']=='text':
        assert ' '.join(preview['text'].split()) in ' '.join(output.split()), repr(output[:160])
    else:
        from PIL import Image
        original = base/preview['path']
        produced = folder/{28:'pattern-2.svg',31:'stripe.ppm'}.get(number,original.name)
        if produced.suffix == '.wav':
            with wave.open(str(produced)) as wav:
                assert wav.getnframes() > 0
        elif produced.suffix == '.svg':
            from xml.etree import ElementTree as ET
            assert len(ET.parse(produced).getroot()) > 0
        else:
            with Image.open(produced) as im:
                if produced.suffix == '.gif':
                    assert im.n_frames > 1
                im.verify()
    if number == 220:
        assert 'room: 2 → 5' in output and 'on_display: True → False' in output
        assert 'Копия без правок совпадает: True' in output
    if number == 221:
        assert 'слово повтор → язык' in run(folder, ['слово повтор'], '')
        assert 'электричество → нужна проверка' in run(folder, ['электричество'], '')
        assert 'АБЗАЦ → структура' in run(folder, ['АБЗАЦ'], '')
    if number == 223:
        out = run(folder, ['--interactive'], 'hint картон\nнеизвестно\nexit\n')
        assert 'Картон: отметь линии сгиба.' in out and 'Не знаю команду.' in out and 'Сеанс завершён.' in out
    if number == 224:
        assert 'Макет музея' in run(folder, ['summary','example.json'],'')
        assert 'Проверено: 3 из 4' in run(folder, ['check','example.json'],'')
        help_text=run(folder,['--help'],'')
        assert 'summary' in help_text and 'check' in help_text
        bad=subprocess.run([sys.executable,'-IB','solution.py','check'],cwd=folder,
            text=True,capture_output=True,timeout=5)
        assert bad.returncode==2 and 'file' in bad.stderr
    if number in interactive:
        data, results = interactive[number]
        output = run(folder, ['--interactive'] if number in (21,22) else [], data)
        assert all(x in output for x in results), output

count = packages = 0
errors = []
for m in catalog:
    if m['courseId'] != 'python' or not m.get('solutionPaths'):
        continue
    source = base/m['solutionPaths'][0]
    project = source.with_name('project.zip')
    for packed in ([False,True] if project.exists() else [False]):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            if packed:
                with ZipFile(project) as z:
                    assert all(Path(n).name == n for n in z.namelist())
                    z.extractall(folder)
            else:
                for f in source.parent.iterdir():
                    if f.suffix in ('.py','.csv','.xml','.txt','.json') and f.name != 'demo.py':
                        (folder/f.name).write_bytes(f.read_bytes())
            try:
                verify(m,folder,int(m['id'].split('-')[-1]))
            except Exception as e:
                errors.append((m['id'], packed, str(e)))
                print(errors[-1],flush=True)
            else:
                count += not packed
                packages += packed
print(f'Passed {count} solutions and {packages} archives, {len(errors)} failed.')
if errors:
    sys.exit(1)
subprocess.run([sys.executable, 'tests/pc_solutions.py'],check=True)
