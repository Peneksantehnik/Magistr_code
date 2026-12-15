import tkinter as tk
root = tk.Tk()
for i in range(2):
    root.columnconfigure(i, weight=1)
    root.rowconfigure(i, weight=1)
    for j in range(2):
        tk.Label(root, text=str(1 + i * 2 + j), relief='solid').grid(row=i, column=j, sticky='nsew')
root.mainloop()
