import tkinter as tk
root = tk.Tk()
field = tk.Entry(root)
field.pack()
out = tk.Label(root)
out.pack()

def measure():
    out.config(text=str(len(field.get())))
tk.Button(root, text='Измерить', command=measure).pack()
root.mainloop()
