import tkinter as tk
root = tk.Tk()
n = tk.IntVar(master=root, value=0)
tk.Label(root, textvariable=n).pack()

def more():
    n.set(min(5, n.get() + 1))

def less():
    n.set(max(0, n.get() - 1))
tk.Button(root, text='+', command=more).pack()
tk.Button(root, text='−', command=less).pack()
root.mainloop()
