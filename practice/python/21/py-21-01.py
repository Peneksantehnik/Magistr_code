import tkinter as tk
root = tk.Tk()
status = tk.Label(root, text='Жду')
status.pack()

def ready():
    status.config(text='Начинаем')
tk.Button(root, text='Готово', command=ready).pack()
root.mainloop()
