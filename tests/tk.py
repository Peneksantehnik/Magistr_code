"""Use xvfb-run -a python3 tests/tk.py on headless Linux."""
from pathlib import Path
import runpy
import tkinter as tk

def check(root):
    root.update()
    buttons = [w for w in root.winfo_children() if isinstance(w, tk.Button)]
    label = next(w for w in root.winfo_children() if isinstance(w, tk.Label))
    def click(index, expected):
        buttons[index].invoke()
        root.update()
        assert str(label['text']).startswith(expected), label['text']
    try:
        if len(buttons)==3:
            click(0,'1')
            click(1,'0')
            click(0,'1')
            click(2,'0')
        else:
            click(0,'Талон 101')
            click(0,'Талон 102')
            click(1,'Приглашается 101')
            click(1,'Приглашается 102')
            click(1,'Нет талонов')
    finally:
        root.destroy()

tk.Tk.mainloop=check
for n in (148,150):
    runpy.run_path(str(Path(f'public-content/courses/python/materials/python-0{n}/solution.py')))
    print(n,'Tk OK')

# Exercise the exact downloaded projects with real Tk under Xvfb.
from time import monotonic, sleep
from zipfile import ZipFile

def check_imitation(slug):
    def interact(root):
        def wait(seconds):
            deadline = monotonic() + seconds
            while monotonic() < deadline:
                root.update()
                sleep(.02)
            root.update()

        root.update()
        children=root.winfo_children()
        original=[w['text'] for w in children if isinstance(w,tk.Label)]
        assert original[0]=='УЧЕБНАЯ ИМИТАЦИЯ'
        start, reset=[w for w in children if isinstance(w,tk.Button)]
        labels=[w for w in children if isinstance(w,tk.Label)]
        def content(): return [w['text'] for w in labels]
        try:
            start.invoke()
            root.update()
            assert content()!=original
            assert content()[0]==original[0]
            if slug=='stuck-progress':
                wait(2.30)
                assert '99%' in content()[1], content()
                wait(.55)
                assert '96%' in content()[1], content()
            if slug=='error-echo':
                assert sum('E-01' in s for s in content())==1
                wait(.75)
                assert sum('E-01' in s for s in content())==2
            reset.invoke()
            wait(.75)
            assert content()==original
            start.invoke()
            wait(6.20)
            assert content()==original
        finally:
            root.destroy()
    tk.Tk.mainloop=interact
    archive=Path('public-content/lesson-packs/block-03/15')/(slug+'.zip')
    with ZipFile(archive) as z:
        exec(compile(z.read('main.py'),str(archive)+'/main.py','exec'), {'__name__':'__main__'})
    print(slug,'Tk OK')

for slug in ('text-glitch','stuck-progress','error-echo'):
    check_imitation(slug)

# These are the exact .py files linked on the lesson pages, not reconstructions.
def walk_widgets(widget):
    for child in widget.winfo_children():
        yield child
        yield from walk_widgets(child)

def check_downloaded_project(slug):
    def interact(root):
        try:
            root.update()
            widgets=list(walk_widgets(root))
            buttons={w['text']:w for w in widgets if isinstance(w,tk.Button)}
            labels=[w for w in widgets if isinstance(w,tk.Label)]
            entries=[w for w in widgets if isinstance(w,tk.Entry)]
            canvases=[w for w in widgets if isinstance(w,tk.Canvas)]

            def click(name, times=1):
                for _ in range(times):
                    buttons[name].invoke()
                    root.update()

            def shows(*phrases):
                output='\n'.join(w['text'] for w in labels)
                assert all(p in output for p in phrases), (slug, phrases, output)

            if slug=='exhibit-planner':
                click('− Макет')
                click('− Постер')
                shows('Свободно: 12 / 12','Материалы: 0 ₽')
                click('+ Макет',2)
                click('+ Постер',10)
                shows('Свободно: 0 / 12','Макеты: 2 • Постеры: 10','Материалы: 460 ₽','Стенд готов')
                click('+ Макет')
                shows('Макеты: 2 • Постеры: 10')
                click('− Постер')
                shows('Свободно: 1 / 12','Материалы: 430 ₽','Планирование')
                click('Очистить план')
                shows('Свободно: 12 / 12','Материалы: 0 ₽')
            elif slug=='contrast-lab':
                def set_values(fg,bg):
                    for e,value in zip(entries,(fg,bg)):
                        e.delete(0,'end')
                        e.insert(0,value)
                    click('Проверить')

                sample=next(w for w in labels if w['text']=='Пример читаемого текста')
                set_values('0','255')
                shows('21.00 : 1 — Подходит')
                assert (sample['fg'],sample['bg'])==('#000000','#ffffff')
                click('Обмен')
                assert [e.get() for e in entries]==['255','0']
                assert (sample['fg'],sample['bg'])==('#ffffff','#000000')
                set_values('128','128')
                shows('1.00 : 1 — Недостаточно')
                for bad in ('256', '-1', 'A', ''):
                    set_values(bad,'0')
                    shows('Введи целые 0–255')
                    assert (sample['fg'],sample['bg'])==('#808080','#808080')
            elif slug=='light-pattern':
                canvas,=canvases
                assert len(canvas.find_all())==12
                click('Оранжевый')
                canvas.event_generate('<Button-1>',x=15,y=15)
                root.update()
                shape,=canvas.find_withtag('cell0_0')
                assert canvas.itemcget(shape,'fill')=='#d99462'
                assert canvas.coords(shape)==[1,1,59,59]
                canvas.event_generate('<Button-1>',x=359,y=239)
                root.update()
                assert len(canvas.find_withtag('cell300_180'))==1
                click('Ластик')
                canvas.event_generate('<Button-1>',x=15,y=15)
                root.update()
                shape,=canvas.find_withtag('cell0_0')
                assert canvas.itemcget(shape,'fill')=='white'
                click('Очистить')
                assert len(canvas.find_all())==12 and not canvas.find_withtag('cell0_0')
            elif slug=='battery-simulator':
                shows('Заряд 60% • Часы 0','Расход 5%/ч')
                click('Турбо')
                click('Час',2)
                shows('Заряд 0% • Часы 2','Расход 30%/ч • Разряжен')
                assert str(buttons['Час']['state'])=='disabled'
                click('Час')
                shows('Заряд 0% • Часы 2')
                click('Зарядить')
                shows('Заряд 20% • Часы 2','Низкий заряд')
                assert str(buttons['Час']['state'])=='normal'
                click('Зарядить',5)
                shows('Заряд 100%')
                click('Новый день')
                shows('Заряд 60% • Часы 0','Расход 5%/ч')
            else:
                raise AssertionError(slug)
        finally:
            root.destroy()
    tk.Tk.mainloop=interact
    number='21' if slug=='exhibit-planner' else '22'
    file=Path('public-content/lesson-packs/block-04')/number/(slug+'.py')
    runpy.run_path(str(file),run_name='__main__')
    print(slug,'Tk OK')

for slug in ('exhibit-planner','contrast-lab','light-pattern','battery-simulator'):
    check_downloaded_project(slug)

# These two direct files are byte-for-byte copies of the original project programs.
import turtle

def audited_lesson(l, name):
    folder=Path(f'public-content/lesson-packs/block-04/{l}')
    path=folder/f'{name}.py'
    with ZipFile(folder/'project-1.zip') as archive:
        assert path.read_bytes()==archive.read('main.py')
    return path

wave=audited_lesson(19,'wave-lab')
def check_wave(screen):
    root=screen.getcanvas().winfo_toplevel()
    canvas=screen.getcanvas()._canvas
    def state(a,p):
        root.update()
        assert any(canvas.itemcget(i,'text')==f'Амплитуда: {a}   Период: {p}'
                   for i in canvas.find_all() if canvas.type(i)=='text')
    def key(key,n=1):
        for _ in range(n):
            canvas.event_generate(f'<KeyPress-{key}>')
            canvas.event_generate(f'<KeyRelease-{key}>')
            root.update()
    try:
        canvas.focus_force()
        state(60,120)
        key('Down',7)
        state(0,120)
        coords=max((canvas.coords(i) for i in canvas.find_all()
                    if canvas.type(i)=='line' and canvas.itemcget(i,'fill')=='#355d80'),key=len)
        assert len(coords)>20 and max(coords[1::2])-min(coords[1::2])==0
        key('Right',10)
        state(0,300)
        key('Up',13)
        state(120,300)
        key('r')
        state(60,120)
    finally:
        screen.bye()

turtle._Screen.mainloop=check_wave
runpy.run_path(str(wave))
print(wave.name,'Turtle OK')

def check_volunteer(root):
    try:
        root.update()
        assert root.title()=='Волонтёрский центр'
        widgets=list(walk_widgets(root))
        metrics=[w for w in widgets if isinstance(w,tk.Label) and w['text'] in ('18\nЗаявок','4\nКоманды')]
        assert len(metrics)==2 and all(w.winfo_ismapped() for w in metrics)
        assert any(isinstance(w,tk.Label) and 'Сбор книг' in w['text'] for w in widgets)
        widths=[w.winfo_width() for w in metrics]
        root.geometry('920x500')
        root.update()
        assert all(w.winfo_width()>before for w,before in zip(metrics,widths))
    finally:
        root.destroy()

tk.Tk.mainloop=check_volunteer
volunteer=audited_lesson(20,'volunteer-center')
runpy.run_path(str(volunteer))
print(volunteer.name,'Tk OK')
