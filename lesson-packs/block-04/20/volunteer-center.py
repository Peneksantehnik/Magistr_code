import tkinter as tk
root = tk.Tk()
root.title('Волонтёрский центр')
root.geometry("700x500")
root.configure(bg="#e9eef5")
side=tk.Frame(root,bg='#24344c',width=145);side.pack(side='left',fill='y');side.pack_propagate(False)
tk.Label(side,text='ЦЕНТР',bg='#24344c',fg='white',font=('Arial',18,'bold')).pack(pady=25)
tk.Button(side,text='Обзор').pack(fill='x',padx=12,pady=5)
tk.Button(side,text='События').pack(fill='x',padx=12,pady=5)
main=tk.Frame(root,bg='#e9eef5');main.pack(side='right',fill='both',expand=True,padx=18,pady=18)
tk.Label(main,text='Сегодня',font=('Arial',24,'bold'),bg='#e9eef5').pack(anchor='w')
row=tk.Frame(main,bg='#e9eef5');row.pack(fill='x',pady=15)
for i in range(2):
    row.columnconfigure(i,weight=1,uniform='a')
    text='18\nЗаявок' if i==0 else '4\nКоманды'
    tk.Label(row,text=text,bg='white',font=('Arial',20),pady=18).grid(row=0,column=i,sticky='ew',padx=4)
tk.Label(main,text='Ближайшее событие\nСбор книг • 17:00',bg='white',font=('Arial',16),pady=20).pack(fill='x')
tk.Label(main,text='Демонстрационные данные',bg='#e9eef5').pack(anchor='w',pady=10)
root.mainloop()
