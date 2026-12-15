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
