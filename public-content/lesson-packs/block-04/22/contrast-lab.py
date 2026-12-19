import tkinter as tk
root = tk.Tk()
root.title('Лаборатория контраста')
root.geometry("700x500")
root.configure(bg="#e9eef5")
tk.Label(root,text='Лаборатория контраста',font=('Arial',22,'bold'),wraplength=640,bg='#e9eef5',fg='#24344c').pack(pady=(22,12))
body=tk.Frame(root,bg='white',padx=24,pady=18);body.pack(fill='both',expand=True,padx=30,pady=(0,22))
tk.Label(body,text='Текст / фон (0–255)',bg='white').pack(anchor='w')
fg=tk.Entry(body);fg.insert(0,'30');fg.pack(fill='x',pady=3)
bg=tk.Entry(body);bg.insert(0,'240');bg.pack(fill='x',pady=3)
sample=tk.Label(body,text='Пример читаемого текста',font=('Arial',19),pady=16);sample.pack(fill='x',pady=8)
result=tk.Label(body,bg='white',font=('Arial',14));result.pack(pady=5)
def luminance(v):
    c=v/255
    if c<=0.04045: return c/12.92
    return ((c+0.055)/1.055)**2.4
def valid(s): return s.isdecimal() and len(s)<=3 and int(s)<=255
def calc():
    x=fg.get();y=bg.get()
    if not valid(x) or not valid(y): result.config(text='Введи целые 0–255');return
    x=int(x);y=int(y);l1=luminance(x);l2=luminance(y);ratio=(max(l1,l2)+.05)/(min(l1,l2)+.05)
    sample.config(fg='#%02x%02x%02x'%(x,x,x),bg='#%02x%02x%02x'%(y,y,y))
    result.config(text='%.2f : 1 — '%ratio+('Подходит' if ratio>=4.5 else 'Недостаточно'))
def swap():
    x=fg.get();y=bg.get();fg.delete(0,'end');fg.insert(0,y);bg.delete(0,'end');bg.insert(0,x);calc()
bar=tk.Frame(body,bg='white');bar.pack(pady=8)
a=tk.Button(bar,text='Проверить',command=calc);a.pack(side='left',padx=6)
b=tk.Button(bar,text='Обмен',command=swap);b.pack(side='left',padx=6)
calc()
root.mainloop()
