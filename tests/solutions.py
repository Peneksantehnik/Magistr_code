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

def verify_fractal(folder):
    from collections import Counter
    from math import hypot, isclose
    from xml.etree import ElementTree as ET

    def draw(depth, ratio, name):
        output = run(folder, ['--depth', str(depth), '--ratio', str(ratio),
                              '--output', name], '')
        counts = [2**level for level in range(depth)]
        assert f'Всего ветвей: {sum(counts)}. По уровням: ' + ', '.join(map(str, counts)) in output
        svg = ET.parse(folder/name).getroot()
        assert svg.tag == '{http://www.w3.org/2000/svg}svg' and svg.get('viewBox') == '0 0 360 270'
        branches = [line for line in svg if line.get('class') == 'branch']
        assert Counter(int(line.get('data-level')) for line in branches) == dict(enumerate(counts, 1))
        trunk = branches[0]
        x, y = (float(trunk.get(key)) for key in ('x2','y2'))
        children = [line for line in branches if line.get('data-level') == '2']
        assert len(children) == 2
        for line in children:
            assert (float(line.get('x1')), float(line.get('y1'))) == (x, y)
            length = hypot(float(line.get('x2'))-x, float(line.get('y2'))-y)
            assert isclose(length, 62*ratio, abs_tol=0.00002)
        assert float(children[0].get('x2')) < x < float(children[1].get('x2'))

    draw(3, 0.5, 'depth-3.svg')
    draw(5, 0.5, 'depth-5.svg')
    draw(5, 0.7, 'longer-depth-5.svg')


def verify_wav_tones(folder):
    marker = b'pre-existing WAV name'
    (folder/'tone-440hz.wav').write_bytes(marker)
    for args,name,frequency in [
        ([], 'tone-440hz-2.wav', 440),
        (['660'], 'tone-660hz.wav', 660),
        (['440'], 'tone-440hz-3.wav', 440),
    ]:
        output = run(folder, args, '')
        assert f'{frequency} Гц / 8000 Гц / 4000 кадров / 0.50 с' in output
        assert f'Файл: {name}' in output
        with wave.open(str(folder/name),'rb') as wav:
            assert (wav.getnchannels(),wav.getsampwidth(),wav.getframerate(),wav.getnframes()) == (1,2,8000,4000)
    assert (folder/'tone-440hz.wav').read_bytes() == marker
    assert (folder/'tone-440hz-2.wav').read_bytes() == (folder/'tone-440hz-3.wav').read_bytes()
    assert (folder/'tone-440hz-2.wav').read_bytes() != (folder/'tone-660hz.wav').read_bytes()
    before = set(folder.iterdir())
    invalid = subprocess.run([sys.executable, '-IB', 'solution.py', 'oops'], cwd=folder,
        capture_output=True, text=True, timeout=10)
    assert invalid.returncode == 2 and 'Traceback' not in invalid.stderr and set(folder.iterdir()) == before


def verify(m, folder, number):
    if number == 154:
        verify_wav_tones(folder)
        return
    if number == 214:
        # The catalog preview describes SVG comparisons, not literal stdout.
        verify_fractal(folder)
        return
    args = ['--smoke'] if number in smoke else ['--apply'] if number == 139 else []
    output = run(folder, args, inputs.get(number,''))
    preview = m['preview']
    if number == 128:  # Bytecode depends on the interpreter version
        assert all('Результат: '+v in output for v in ('11','20'))
    elif number == 136:
        assert output.count('Ошибка меньше 1e-6') == 2
    elif number == 188:
        # This preview explains the rule; the solution shows actual/expected pairs.
        assert output.splitlines() == [
            'Получено: Мягкая посадка Ожидается: Мягкая посадка',
            'Получено: None Ожидается: None',
            'Получено: Слишком быстро Ожидается: Слишком быстро',
            'Получено: None Ожидается: None',
            'Получено: Мягкая посадка Ожидается: Мягкая посадка',
            '5 из 5. Порог посадки.',
        ], output
    elif number == 215:
        # The catalog preview summarizes two activities, not terminal output.
        delivered = run(folder, [], '4 9\n8 3\n6 6\n0 5\n7 0\n\n')
        results = [
            line.split(': ')[-1] for line in delivered.splitlines()
            if 'стойка,' in line
        ]
        assert results == [
            'Левая стойка, 4 м.', 'Правая стойка, 3 м.', 'Левая стойка, 6 м.',
            'Левая стойка, 0 м.', 'Правая стойка, 0 м.',
        ], delivered
        invalid = run(folder, [], '1\nслово 2\n-1 0\n8 3\n\n')
        for message in ('Нужно ровно два числа.', 'Нужны целые числа.',
                        'Расстояние не может быть отрицательным.', 'Правая стойка, 3 м.'):
            assert message in invalid, invalid
        assert delivered.endswith('Диспетчер завершил смену.\n')
        assert invalid.endswith('Диспетчер завершил смену.\n')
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
    if m['id'] == 'python-0188':
        project = source.with_name('lunar-threshold.zip')
        files = {'lunar-threshold.html', 'task.md', 'instructions.md', 'starter.py', 'solution.py'}
        with ZipFile(project) as box:
            assert box.testzip() is None
            assert len(box.namelist()) == len(files) and set(box.namelist()) == files
            for name in files:
                assert box.read(name) == (source.parent/name).read_bytes(), name
    elif m['id'] == 'python-0214':
        project = source.with_name('fractal-gallery.zip')
        assert project.is_file(), project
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
# Python 19: exercise the exact published file and the ZIP's runnable copy.
rental = base/'lesson-packs/block-04/19'
with ZipFile(rental/'project-2.zip') as archive:
    assert archive.read('main.py') == (rental/'rental-counter.py').read_bytes()
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for data in ((rental/'rental-counter.py').read_bytes(), archive.read('main.py')):
            (folder/'solution.py').write_bytes(data)
            clean = run(folder, [], '1\n2\n3\n2\n1\n4\n')
            assert 'Остаток 4 Выдано 2 Выручка 240' in clean and clean.endswith('Итог 5 240\n')
            bad = run(folder, [], '1\n\n3\n2\nдва\n3\n1\n0\n1\n-1\n1\n7\n2\n1\n3\n4\n')
            assert bad.count('Введи целое число, например 2.') == 2, bad
            assert bad.count('Операция отклонена') == 4, bad
            assert bad.count('Остаток 6 Выдано 0 Выручка 0') == 3 and bad.endswith('Итог 6 0\n'), bad
print('Python 19 rental: valid and invalid sequences passed for the direct file and archive.')
# Keep each terminal project's documented example in sync with its real download.
import re
console_root = base/'lesson-packs/block-05'
console_cases = {
    (27,2): ('subtitle-editor', '1\n00:60|bad\n1\n00:04|yes\n1\n00:03|older\n1\n00:08|a|b\n3\n4\n3\n0\n',
             ('Ошибка формата','Время должно возрастать','Фраз: 1 | Символов: 3','Фраз: 0 | Символов: 0')),
    (28,1): ('concert-setlist', '1\nTrack\n90\n3\n2\n1\n6\n1\nwrong\n5\n0\n',
             ('Неверный номер','Ошибка данных','1 Track | старт: 0 | длительность: 90','Итого: 90 с')),
    (28,2): ('color-tokens', '1\n\n1\n9\n2\n0\n',
             ('Неверная позиция','Ходов осталось: 10','Обменяй позиции 1 и 2')),
    (29,1): ('trip-expenses', '1\nА\n1\nБ\n2\n1\n101\n4\n4\n3\n0\n',
             ('Б -> А : 50 руб.','1 А | баланс: 50','2 Б | баланс: -50')),
    (29,2): ('task-dependencies', '1\nА\n0\n2\n1\n1\n4\n0\n',
             ('Ошибка данных','Выполнить: 1 А','План готов: 1 задач')),
    (29,3): ('word-ladder', '1\nGOLD\n1\nCOLD\n1\nGOLF\n1\n3\n4\n3\n0\n',
             ('Недопустимый ход','Тупик: допустимых ходов нет','Раунд завершён','COLD -> GOLD -> GOLF','Перезапуск')),
}
for (number,card),(name,edge,checks) in console_cases.items():
    project_folder = console_root/str(number)
    brief = (project_folder/f'project-{card}.md').read_text('utf8')
    sample, expected = re.findall(r'```text\n(.*?)\n```',brief,re.S)[:2]
    data = (project_folder/(name+'.py')).read_bytes()
    with ZipFile(project_folder/f'project-{card}.zip') as archive:
        assert data == archive.read('main.py')
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder/'solution.py').write_bytes(data)
        actual = run(folder, [], sample+'\n')
        offset = 0
        for line in expected.splitlines():
            offset = actual.index(line, offset) + len(line)
        actual = run(folder, [], edge)
        assert all(line in actual for line in checks), (name,actual)
        if name == 'trip-expenses':
            assert actual.count('Б -> А : 50 руб.') == 2, actual
        if name == 'color-tokens':
            assert actual.count('Ходов осталось: 10') == 4, actual
print('Python 27–29: all six documented examples and six extra scenarios passed.')
print(f'Passed {count} solutions and {packages} archives, {len(errors)} failed.')
sys.exit(bool(errors))
