import tkinter as tk
root = tk.Tk()
canvas = tk.Canvas(root, width=200, height=200)
canvas.pack()
score = 0

def draw():
    global center
    center = 40 if score % 2 == 0 else 160
    canvas.delete('all')
    canvas.create_oval(center - 15, center - 15, center + 15, center + 15, fill='red')
    root.title(str(score))

def hit(e):
    global score
    if (e.x - center) ** 2 + (e.y - center) ** 2 <= 225:
        score += 1
        draw()
canvas.bind('<Button-1>', hit)
draw()
root.mainloop()
