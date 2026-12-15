import tkinter as tk
root = tk.Tk()
score = 0

def click():
    global score
    score += 1
    if score == 5:
        button.config(text='Финиш', state='disabled')
    else:
        button.config(text=str(score))
button = tk.Button(root, text='0', command=click)
button.pack()
root.mainloop()
