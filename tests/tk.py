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
