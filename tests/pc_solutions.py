"""Run first-party standalone solutions downloaded from the two PC Python lessons."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

scenarios = {
  (53,'Решения.zip'): [
    [('Лунный кот\nсиний\n','Команда Лунный кот, ждём вас! Цвет: синий')],
    [('Лис\n12\n','Талисман Лис, кабинет 12'),('Выдра\n27\n','Талисман Выдра, кабинет 27')],
    [('20\n30\n','Площадь: 600 см²\nПериметр: 100 см'),('4\n7\n','Площадь: 28 см²\nПериметр: 22 см')],
    [('3\n20\n','200 секунд'),('0\n59\n','59 секунд')],
    [('1200\n25\n','900 руб.'),('1200\n0\n','1200 руб.'),('99\n10\n','89 руб.')]
  ],
  (53,'Дополнительные решения.zip'): [
    [('23\n5\n','В каждом: 4\nОстаток: 3'),('12\n3\n','В каждом: 4\nОстаток: 0')],
    [('2\n3\n','260 + 225 = 485'),('0\n1\n','0 + 75 = 75')]
  ],
  (54,'Решения.zip'): [
    [('3\n800\n900\n1300\n','3000 г\nМожно'),('3\n800\n900\n1301\n','3001 г\nПеревес')],
    [('-1\n','замерзает'),('0\n','норма'),('2\n','норма')],
    [('2\n0\n5\n1\n4\n','Итог: 12'),('0\n0\n0\n0\n0\n','Итог: 0')],
    [('да\nнет\nстоп\n','Получено',2),('стоп\n','Получено',0)],
    [('1\n2\n0\n3\n4\n','Чётных: 3'),('-2\n-1\n7\n9\n11\n','Чётных: 1')]
  ],
  (54,'Дополнительные решения.zip'): [
    [('-5\n-2\n-8\n-1\n','Минимум: -8; максимум: -1'),('8\n8\n8\n8\n','Минимум: 8; максимум: 8')],
    [('1\n5\n5\n','Сдача: 1'),('6\n5\n5\n','Номинал не принят',1),('5\n5\n','Сдача: 0')]
  ]
}
count=0
for (lesson,archive), solutions in scenarios.items():
    path=Path(f'public-content/lesson-packs/pc/pc-lesson-{lesson}')/archive
    with ZipFile(path) as z, TemporaryDirectory() as temp:
        for i,cases in enumerate(solutions,1):
            name=f'{i:02d}.py'
            (Path(temp)/name).write_bytes(z.read(name))
            for inp,expected,*repeats in cases:
                r=subprocess.run([sys.executable,'-IB',name],cwd=temp,input=inp,encoding='utf-8',
                                 capture_output=True,timeout=5,check=True)
                if repeats:
                    assert r.stdout.count(expected)==repeats[0],(lesson,name,repr(r.stdout))
                else:
                    assert expected in r.stdout,(lesson,name,repr(r.stdout))
                count+=1
print(f'{count} scenarios passed for {sum(map(len,scenarios.values()))} standalone PC solutions.')

project_cases = {
    53: [('Роботы\n3\n2\n', 'Обычные (3 шт.): 540\nЛьготные (2 шт.): 240\nИтог: 780'),
         ('Космос\n0\n2\n', 'Обычные (0 шт.): 0\nЛьготные (2 шт.): 240\nИтог: 240')],
    54: [('2\n3\n5\n6\n9\n', 'Лёгких: 1; обычных: 2; тяжёлых: 2\nСамая тяжёлая: 9 кг'),
         ('1\n2\n1\n2\n2\n', 'Лёгких: 5; обычных: 0; тяжёлых: 0\nСамая тяжёлая: 2 кг')],
}
for lid, cases in project_cases.items():
    path=Path(f'public-content/lesson-packs/pc/pc-lesson-{lid}/Проект-01.zip')
    with ZipFile(path) as archive, TemporaryDirectory() as temp:
        (Path(temp)/'solution.py').write_bytes(archive.read('solution.py'))
        for inp,expected in cases:
            r=subprocess.run([sys.executable,'-IB','solution.py'],cwd=temp,input=inp,encoding='utf-8',
                             capture_output=True,timeout=5,check=True)
            assert expected in r.stdout, (lid, r.stdout)
            count+=1
print('PC project scripts: 4 examples passed.')
