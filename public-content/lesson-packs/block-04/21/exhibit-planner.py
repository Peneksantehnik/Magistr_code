import tkinter as tk
root = tk.Tk()
root.title('Планировщик стенда')
root.geometry("700x500")
root.configure(bg="#e9eef5")
tk.Label(root,text='Планировщик стенда',font=('Arial',22,'bold'),wraplength=640,bg='#e9eef5',fg='#24344c').pack(pady=(22,12))
body=tk.Frame(root,bg='white',padx=24,pady=18);body.pack(fill='both',expand=True,padx=30,pady=(0,22))
models=0;posters=0
result=tk.Label(body,font=('Arial',19),bg='white');result.pack(pady=12)
status=tk.Label(body,bg='white');status.pack()
def update():
    result.config(text='Свободно: '+str(12-models-posters)+' / 12\nМакеты: '+str(models)+' • Постеры: '+str(posters)+'\nМатериалы: '+str(models*80+posters*30)+' ₽')
    status.config(text='Стенд готов' if models+posters==12 else 'Планирование')
def add_model():
    global models
    if models+posters<12: models+=1
    update()
def add_poster():
    global posters
    if models+posters<12: posters+=1
    update()
def remove_model():
    global models
    models=max(0,models-1);update()
def remove_poster():
    global posters
    posters=max(0,posters-1);update()
def reset():
    global models,posters
    models=0;posters=0;update()
bar=tk.Frame(body,bg='white');bar.pack(pady=12)
a=tk.Button(bar,text='+ Макет',command=add_model);a.grid(row=0,column=0,padx=5,pady=4)
b=tk.Button(bar,text='+ Постер',command=add_poster);b.grid(row=0,column=1,padx=5,pady=4)
c=tk.Button(bar,text='− Макет',command=remove_model);c.grid(row=1,column=0,padx=5,pady=4)
d=tk.Button(bar,text='− Постер',command=remove_poster);d.grid(row=1,column=1,padx=5,pady=4)
e=tk.Button(body,text='Очистить план',command=reset);e.pack()
update()
root.mainloop()
