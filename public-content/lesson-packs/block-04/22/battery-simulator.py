import tkinter as tk
root = tk.Tk()
root.title('Симулятор аккумулятора')
root.geometry("700x500")
root.configure(bg="#e9eef5")
tk.Label(root,text='Симулятор аккумулятора',font=('Arial',22,'bold'),wraplength=640,bg='#e9eef5',fg='#24344c').pack(pady=(22,12))
body=tk.Frame(root,bg='white',padx=24,pady=18);body.pack(fill='both',expand=True,padx=30,pady=(0,22))
charge=60;hours=0;rate=5
result=tk.Label(body,font=('Arial',19),bg='white');result.pack(pady=10)
canvas=tk.Canvas(body,width=400,height=30,bg='white',highlightthickness=0);canvas.pack(pady=8)
def update():
    result.config(text='Заряд '+str(charge)+'% • Часы '+str(hours)+'\nРасход '+str(rate)+'%/ч • '+('Разряжен' if charge==0 else 'Низкий заряд' if charge<=20 else 'Работает'))
    canvas.delete('all');canvas.create_rectangle(0,0,400,30,fill='#dce4ef',outline='');canvas.create_rectangle(0,0,charge*4,30,fill='#c16c57' if charge<=20 else '#597d70',outline='')
    d.config(state='disabled' if charge==0 else 'normal')
def eco():
    global rate
    rate=5;update()
def normal():
    global rate
    rate=15;update()
def turbo():
    global rate
    rate=30;update()
def tick():
    global charge,hours
    if charge>0: charge=max(0,charge-rate);hours+=1
    update()
def recharge():
    global charge
    charge=min(100,charge+20);update()
def reset():
    global charge,hours,rate
    charge=60;hours=0;rate=5;update()
bar=tk.Frame(body,bg='white');bar.pack(pady=8)
a=tk.Button(bar,text='Эко',command=eco);a.pack(side='left',padx=4)
b=tk.Button(bar,text='Обычный',command=normal);b.pack(side='left',padx=4)
c=tk.Button(bar,text='Турбо',command=turbo);c.pack(side='left',padx=4)
d=tk.Button(body,text='Час',command=tick);d.pack(fill='x',pady=4)
e=tk.Button(body,text='Зарядить',command=recharge);e.pack(fill='x',pady=4)
f=tk.Button(body,text='Новый день',command=reset);f.pack(fill='x',pady=4)
update()
root.mainloop()
