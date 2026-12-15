"""Run in a virtual display. Exercise Tk, Turtle callbacks, shapes and GIF pixels."""
import contextlib
import io
import json
import math
import os
import runpy
import tempfile
import tkinter as tk
import turtle
from pathlib import Path
from unittest.mock import patch
from PIL import Image

root = Path('dist/practice').resolve()
rows = json.loads((root/'index.json').read_text())
screen = turtle.Screen()
screen.tracer(0,0)
endpoints = [(90,0),(60,40),(0,0),(0,0),(100,0),(120,0),(0,0),(0,0),(0,0),(0,50),
             (110,60),(-60,-30),(0,0),(90,0),(0,0),(0,0),(-40,-40),(0,100),(0,0),(0,80),
             (0,-60),(0,0),(120*math.sqrt(2),0),(0,0),(0,0)]


def check_turtle(script,key):
    screen.clear()
    screen.tracer(0,0)
    events = {}
    def keyboard(fn,name):
        screen.onkey(fn,name)
        events[name]=fn
    def mouse(fn):
        screen.onclick(fn)
        events['click']=fn
    def drag(pen,fn):
        events['drag']=fn
    with patch.object(turtle,'done',screen.update),patch.object(turtle,'onkey',keyboard), \
         patch.object(turtle,'onscreenclick',mouse),patch.object(turtle.Turtle,'ondrag',drag):
        env = runpy.run_path(str(script))
        pen = env['t']
        if key.startswith('py-5-'):
            x,y = endpoints[int(key[-2:])-1]
            assert pen.distance(x,y)<1e-5 and len(screen.getcanvas().find_all())>1,(key,pen.pos())
            return
        assert events,key
        def fire(name,*args):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                events[name](*args)
                screen.update()
            return out.getvalue().strip()
        n = int(key[-2:])
        for name in events:
            if name in ('click','drag'):
                fire(name,30,40)
                fire(name,-120,-130)
            else:
                fire(name)
        if n==1: assert pen.distance(25,0)<0.001
        if n==2: assert pen.heading()==45
        if n==3: assert len(pen.items)==1
        if n==4: assert fire('click',5,9)=='5 9'
        if n in (5,8,9): assert pen.distance(-120,-130)<0.001
        if n in (6,15,22): assert pen.distance(0,0)<0.001
        if n==7: assert pen.pencolor()=='blue'
        if n==10: assert pen.pensize()==4
        if n==11: assert pen.distance(30,0)<0.001 and pen.heading()==0
        if n==12: assert pen.distance(-120,-136)<0.001
        if n==13: assert pen.pensize()==9
        if n==14: assert pen.pencolor()=='blue'
        if n==16: assert pen.distance(-120,-140)<0.001
        if n==17: assert pen.distance(-100,-100)<0.001
        if n==18: assert pen.distance(120,-138)<0.001
        if n==19: assert fire('click',3,4)=='25'
        if n==20: assert pen.pencolor()=='blue' and pen.pensize()==8
        if n==21: assert fire('click',60,80)=='точно' and fire('click',100,1)=='мимо'
        if n==23: assert pen.distance(-108,-117)<0.001
        if n==24: assert pen.distance(-120,-130)<0.001
        if n==25: assert pen.distance(0,-math.hypot(120,130))<0.001


def check_tk(window):
    window.update()
    w = window.winfo_children()
    def value(): return str(w[0].cget('text'))
    if lesson=='20':
        assert window.grid_size()==(2,2)
        if strong:
            window.geometry('400x300')
            window.update()
            assert all(child.winfo_width()==200 for child in w)
    elif lesson=='21':
        if strong:
            for i in range(7):w[1].invoke()
            assert value()=='5'
            for i in range(6):w[2].invoke()
            assert value()=='0'
        else:
            w[1].invoke()
            assert value()=='Начинаем'
    elif lesson=='22':
        for s,expected in ([('125','2 ч 5 мин'),('x','Ошибка')] if strong else [('дом 1','5')]):
            w[0].delete(0,'end')
            w[0].insert(0,s)
            w[2].invoke()
            assert w[1]['text']==expected
    elif lesson=='38':
        if strong:
            w[1].invoke()
            assert value()=='3' and len(window.tk.call('after','info'))==1
        window.after(3300 if strong else 1150,window.quit)
        original_loop(window)
        assert value()==('0' if strong else 'Старт')
    elif lesson=='39':
        if strong:
            for x,result in [(40,'1'),(40,'1'),(160,'2')]:
                w[0].event_generate('<Button-1>',x=x,y=x)
                assert window.title()==result
        else:
            for i in range(6): w[0].invoke()
            assert value()=='Финиш' and w[0]['state']=='disabled'
    else:
        raise AssertionError(lesson)
    window.destroy()


original_loop = tk.Tk.mainloop
total = 0
with tempfile.TemporaryDirectory() as work, contextlib.chdir(work):
    for row in rows:
        if row['mode']=='console': continue
        key = row['id']
        script = root.parent/row['folder']/(key+'.py')
        lesson = row['lessonId'].split('-')[-1]
        strong = row['group']=='strong'
        if row['mode']=='turtle':
            check_turtle(script,key)
        elif lesson=='34':
            runpy.run_path(str(script))
            with Image.open('loop.gif' if strong else 'blink.gif') as f:
                assert f.n_frames==(8 if strong else 2) and f.info['loop']==0
                for i in range(f.n_frames):
                    f.seek(i)
                    assert f.info['duration']==(100 if strong else 300)
                    frame = f.convert('L')
                    if strong:
                        left = min(i,8-i)*14
                        assert frame.point(lambda x:255-x).getbbox()==(left,12,left+8,20)
                    else:
                        assert frame.getpixel((16,16))==(0 if i else 255)
        else:
            with patch.object(tk.Tk,'mainloop',check_tk):
                runpy.run_path(str(script))
        total += 1
screen.bye()
print(total,'graphical programs OK')
