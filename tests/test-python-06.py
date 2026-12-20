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
