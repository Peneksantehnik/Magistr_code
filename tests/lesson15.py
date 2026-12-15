"""Run the exact downloadable solutions for the terminal games."""
from pathlib import Path
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

assets = Path('public-content/lesson-packs/block-03/15')
cases = [
    ('tasks-solutions.zip', '01.py', '2\n', ['Маска: [x_x]']),
    ('tasks-solutions.zip', '01.py', '9\n', ['Введи 1, 2 или 3']),
    ('tasks-solutions.zip', '02.py', '1\n', ['##....']),
    ('tasks-solutions.zip', '02.py', '3\n', ['######']),
    ('tasks-solutions.zip', '03.py', '', ['[*]', '[**]', '[***]', '[****]']),
    ('tasks-solutions.zip', '04.py', '', ['@......', '..@....', '....@..', '......@']),
    ('tasks-solutions.zip', '05.py', '\nx\n\nq\n', ['Сбой: #\n', 'Сбой: ##\n','Экран восстановлен']),
    ('tasks-solutions.zip', '05.py', '\n\n\n\n', ['Сбой: ####', 'Экран восстановлен']),
    ('extra-solutions.zip', '01.py', '', ['....*....', '...*.*...', '..*...*..', '.*.....*.', '*.......*']),
    ('extra-solutions.zip', '02.py', '', ['@....', '.@...', '..@..', '...@.', '....@', '...@.', '..@..', '.@...', '@....']),
    ('extra-solutions.zip', '03.py', '\nm\n\nm\n\nq\n', ['####....', '##....##', '####....', 'Сеанс завершён']),
    ('project-1.zip', 'main.py', 'u\n1\n2\n1\n2\n2\n', ['Введи 1, 2 или q', 'Победа! Ядро поймано']),
    ('project-1.zip', 'main.py', '2\n', ['Проигрыш: попал на щит']),
    ('project-1.zip', 'main.py', '1\n2\n1\n2\n1\n', ['Проигрыш: закончились ходы']),
    ('project-1.zip', 'main.py', 'q\n', ['Раунд остановлен']),
    ('project-2.zip', 'main.py', 'п\nп\nи\nз\nи\nз\nи\n', ['Команда неизвестна или не хватает энергии','Победа! Глитч-босс повержен']),
    ('project-2.zip', 'main.py', 'и\n'+'з\n'*6, ['Щит отразил импульс', 'Проигрыш: ходов больше нет']),
    ('project-2.zip', 'main.py', 'q\n', ['Раунд остановлен']),
]
for archive, entry, input_text, expected in cases:
    with ZipFile(assets/archive) as bundle, TemporaryDirectory() as work:
        script = Path(work)/entry
        script.write_bytes(bundle.read(entry))
        run = subprocess.run([sys.executable,'-IB',entry],cwd=work,input=input_text,
            capture_output=True,text=True,encoding='utf-8',timeout=5,
            env={'HOME':work,'TMPDIR':work,'PATH':os.defpath,'LANG':'C.UTF-8'})
        assert run.returncode == 0, (archive,entry,run.stderr)
        output=run.stdout
        for line in expected:
            assert line in output, (archive,entry,line,run.stdout)
            output=output[output.index(line)+len(line):]
        assert list(Path(work).iterdir()) == [script]
print(f'Lesson 15: {len(cases)} passing scenarios across 10 programs')
