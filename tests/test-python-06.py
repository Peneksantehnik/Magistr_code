"""Regression cases for the released standalone block 06 program downloads."""
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

block = Path('public-content/lesson-packs/block-06')
checks = {
    31: ('filming-schedule', 'plan\nabc\n600\n20\n15\nplan\n540\n539\n20\n15\nplan\n540\n545\n20\n1\nplan\n540\n600\n20\n15\nexit\n',
         ('Введи целое число', 'Ошибка диапазона', 'Окна: 0', 'Окна: 3', '570 590', 'Последнее окончание: 590')),
    32: ('mosaic-editor', 'paint\n0\n1\n1\ncount\npaint\n\n1\n0\npaint\n4\n1\n1\npaint\n0\n1\n2\nshow\ncount\nclear\ncount\nexit\n',
         ('Клеток: 1', 'Введи целое число', 'Ошибка', 'Ошибка', '.#..\n....\n....\n....', 'Клеток: 1', 'Клеток: 0')),
    33: ('workstation-planner', 'add\nA\n5\nadd\nB\n5\nadd\nC\n2\nadd\nX\n0\nadd\n \n9\nadd\nY\nпять\nplan\nclear\nplan\nexit\n',
         ('Ошибка', 'Ошибка', 'Ошибка', 'A: A', 'B: B', 'A: C', 'Нагрузки: 7 5', 'Завершение: 7', 'Нагрузки: 0 0')),
    35: ('studio-booking', 'book\n10\nЛаб\nbook\nдесять\nДругая\ncancel\n\nbook\n10\nДругая\nbook\n18\nДругая\nshow\ncancel\n10\nshow\nexit\n',
         ('Бронь создана', 'Введи целое число', 'Введи целое число', 'Отказ', 'Отказ', '10 Лаб', 'Отменено', 'Свободно')),
}
for number, (filename, inputs, outputs) in checks.items():
    folder = block / str(number)
    downloaded = (folder / (filename + '.py')).read_bytes()
    with ZipFile(folder / 'project-1.zip') as archive:
        assert archive.read('main.py') == downloaded
        brief = archive.read('Задание.md').decode('utf8')
    sample, expected = re.findall(r'```text\n(.*?)\n```', brief, re.S)
    with TemporaryDirectory() as tmp:
        target = Path(tmp) / (filename + '.py')
        target.write_bytes(downloaded)
        for entries, observed in [(sample + '\n', (expected,)), (inputs, outputs)]:
            p = subprocess.run([sys.executable, '-I', target], cwd=tmp, input=entries,
                               text=True, capture_output=True, timeout=5,
                               env={'HOME': tmp, 'TMPDIR': tmp, 'LANG': 'C.UTF-8', 'PATH': os.defpath})
            assert p.returncode == 0 and not p.stderr, (number, p.stderr)
            offset = 0
            for line in observed:
                assert line in p.stdout[offset:], (number, line, p.stdout)
                offset = p.stdout.index(line, offset) + len(line)
            assert set(Path(tmp).iterdir()) == {target}, (number, 'unexpected extra files')
    print(f'Python {number}: documented example and edge cases passed.')

# Lesson 30 intentionally needs a separate editable data file, so keep its ZIP.
with ZipFile(block / '30/project-1.zip') as archive, TemporaryDirectory() as tmp:
    working = Path(tmp)
    journal = working / 'sessions.txt'
    main = working / 'main.py'
    main.write_bytes(archive.read('main.py'))
    journal.write_bytes(archive.read('sessions.txt'))
    def command(entries):
        result = subprocess.run([sys.executable, '-I', main], cwd=working, input=entries,
                                text=True, capture_output=True, timeout=5)
        assert not result.returncode and not result.stderr, result.stderr
        return result.stdout
    assert 'Минут: 45' in command('add\nЭскиз\n25\ntotal\nexit\n')
    assert 'Минут: 45' in command('total\nexit\n')
    journal.unlink()
    nothing = command('show\ntotal\nexit\n')
    assert 'Журнал пуст' in nothing and 'Минут: 0' in nothing and not journal.exists()
    assert 'Сохранено' in command('add\nНовая\n3\nexit\n')
    assert journal.read_text() == 'Новая;3\n'
    journal.write_text('Целая;20\nошибка\nБитая;abc\nДругая;0\nПродолжение;7',encoding='utf8')
    sums = command('total\nadd\nФинал\n5\ntotal\nexit\n')
    assert sums.count('Испорченных строк пропущено: 3') == 2, sums
    assert 'Минут: 27' in sums and 'Минут: 32' in sums, sums
    assert journal.read_text().endswith('Продолжение;7\nФинал;5\n')
    print('Python 30: documented example, reload, missing file, and damaged lines passed.')

# Compare the actual rendered preview frame-by-frame to what the student downloads.
from PIL import Image, ImageChops
with ZipFile(block / '34/project-1.zip') as archive, TemporaryDirectory() as tmp:
    working = Path(tmp)
    main = working / 'main.py'
    main.write_bytes(archive.read('main.py'))
    sample = subprocess.run([sys.executable, '-I', main], cwd=working, text=True,
                            capture_output=True, timeout=10)
    assert sample.returncode == 0 and sample.stdout.strip() == 'GIF готов', sample.stderr
    direct = block / '34/project-1/Результат.gif'
    assert direct.read_bytes() == archive.read('Результат.gif')
    with Image.open(working / 'Результат.gif') as rendered, Image.open(direct) as reference:
        for image in (rendered, reference):
            assert image.n_frames == 36 and image.size == (240,160) and image.info['loop'] == 0
        for n in range(36):
            rendered.seek(n)
            reference.seek(n)
            assert rendered.info['duration'] == reference.info['duration'] == 90
            assert not ImageChops.difference(rendered.convert('RGB'), reference.convert('RGB')).getbbox(), n
    print('Python 34: generated GIF matches all 36 reference frames and timings.')
