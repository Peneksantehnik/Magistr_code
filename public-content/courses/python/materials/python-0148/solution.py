import sys
def update(value,delta):
    return min(9,max(0,value+delta))
if '--smoke' in sys.argv:
    assert update(0,-1)==0 and update(9,1)==9 and update(0,1)==1
    print('Модель: 3 проверки')
else:
    import tkinter as tk
    root=tk.Tk();root.title('Счётчик');n=tk.IntVar(value=0)
    def apply(delta):n.set(update(n.get(),delta))
    tk.Label(root,textvariable=n,font=('TkDefaultFont',32)).pack()
    tk.Button(root,text='+',command=lambda:apply(1)).pack(fill='x')
    tk.Button(root,text='−',command=lambda:apply(-1)).pack(fill='x')
    tk.Button(root,text='Сбросить',command=lambda:n.set(0)).pack(fill='x')
    root.bind('<Up>',lambda _:apply(1));root.bind('<Down>',lambda _:apply(-1));root.mainloop()
