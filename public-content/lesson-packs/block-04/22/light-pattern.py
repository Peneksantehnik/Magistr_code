import tkinter as tk
root = tk.Tk()
root.title('Сборка светового узора')
root.geometry("700x500")
root.configure(bg="#e9eef5")
tk.Label(root,text='Сборка светового узора',font=('Arial',22,'bold'),wraplength=640,bg='#e9eef5',fg='#24344c').pack(pady=(22,12))
body=tk.Frame(root,bg='white',padx=24,pady=18);body.pack(fill='both',expand=True,padx=30,pady=(0,22))
color='#355d80'
status=tk.Label(body,text='Синий',bg='white');status.pack()
canvas=tk.Canvas(body,width=360,height=240,bg='white',highlightthickness=0);canvas.pack(pady=8)
def grid():
    canvas.delete('all')
    for i in range(7): canvas.create_line(i*60,0,i*60,240,fill='#aab4c2')
    for i in range(5): canvas.create_line(0,i*60,360,i*60,fill='#aab4c2')
def select(new,name):
    global color
    color=new;status.config(text=name)
def blue(): select('#355d80','Синий')
def green(): select('#597d70','Зелёный')
def orange(): select('#d99462','Оранжевый')
def erase(): select('white','Ластик')
def paint(event):
    if 0<=event.x<360 and 0<=event.y<240:
        x=event.x//60*60;y=event.y//60*60
        tag='cell'+str(x)+'_'+str(y);canvas.delete(tag)
        canvas.create_rectangle(x+1,y+1,x+59,y+59,fill=color,outline='',tags=tag)
canvas.bind('<Button-1>',paint)
bar=tk.Frame(body,bg='white');bar.pack()
a=tk.Button(bar,text='Синий',command=blue);a.pack(side='left',padx=2)
b=tk.Button(bar,text='Зелёный',command=green);b.pack(side='left',padx=2)
c=tk.Button(bar,text='Оранжевый',command=orange);c.pack(side='left',padx=2)
d=tk.Button(bar,text='Ластик',command=erase);d.pack(side='left',padx=2)
e=tk.Button(bar,text='Очистить',command=grid);e.pack(side='left',padx=2)
grid()
root.mainloop()
