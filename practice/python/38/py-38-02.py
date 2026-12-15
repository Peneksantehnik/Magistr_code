import tkinter as tk
root = tk.Tk()
label = tk.Label(root)
label.pack()
job = None

def tick(n):
    global job
    label.config(text=str(n))
    job = root.after(1000, tick, n - 1) if n else None

def restart():
    if job is not None:
        root.after_cancel(job)
    tick(3)
tk.Button(root, text='Снова', command=restart).pack()
restart()
root.mainloop()
