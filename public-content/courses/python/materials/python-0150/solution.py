from collections import deque
import sys
def take(queue, number):
    queue.append(number);return number+1
def serve(queue):
    return queue.popleft() if queue else None
if '--smoke' in sys.argv:
    q=deque();next_=take(q,101);next_=take(q,next_)
    assert [serve(q),serve(q),serve(q)]==[101,102,None]
    print('FIFO подтверждён')
else:
    import tkinter as tk
    root=tk.Tk();root.title('Учебная очередь')
    q=deque();index=tk.IntVar(value=101);message=tk.StringVar(value='Нет талонов')
    def add():
        n=index.get();index.set(take(q,n));message.set(f'Талон {n}; ждут: {len(q)}')
    def advance():
        n=serve(q);message.set(f'Приглашается {n}' if n else 'Нет талонов')
    tk.Label(root,textvariable=message).pack(padx=18,pady=10)
    tk.Button(root,text='Взять талон',command=add).pack(fill='x')
    tk.Button(root,text='Следующий',command=advance).pack(fill='x')
    root.mainloop()
