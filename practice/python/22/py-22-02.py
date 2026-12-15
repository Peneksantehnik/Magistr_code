import tkinter as tk
root = tk.Tk()
e = tk.Entry(root)
e.pack()
out = tk.Label(root)
out.pack()

def convert():
    s = e.get()
    if s.isdecimal() and len(s) <= 9:
        n = int(s)
        out.config(text=f'{n // 60} ч {n % 60} мин')
    else:
        out.config(text='Ошибка')
tk.Button(root, text='Перевести', command=convert).pack()
root.mainloop()
