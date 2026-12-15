import tkinter as tk
root = tk.Tk()
label = tk.Label(root, text='Пауза')
label.pack()

def start():
    label.config(text='Старт')
root.after(1000, start)
root.mainloop()
