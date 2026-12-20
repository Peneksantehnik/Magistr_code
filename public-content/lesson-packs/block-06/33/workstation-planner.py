def plan(names,times):
    order=list(range(len(names)))
    for i in range(len(order)):
        for j in range(len(order)-1):
            if times[order[j]]<times[order[j+1]]:
                order[j],order[j+1]=order[j+1],order[j]
    a=b=0
    for i in order:
        if a<=b:
            print('A:',names[i]); a+=times[i]
        else:
            print('B:',names[i]); b+=times[i]
    print('Нагрузки:',a,b)
    print('Завершение:',max(a,b))
names=[]; times=[]
while True:
    cmd=input('add/plan/clear/exit: ')
    if cmd=='exit': break
    elif cmd=='plan': plan(names,times)
    elif cmd=='clear': names=[]; times=[]
    elif cmd=='add':
        name=input().strip(); t=input()
        if name and t.isascii() and t.isdecimal() and len(t)<=6 and int(t)>0:
            names.append(name); times.append(int(t))
        else: print('Ошибка')
    else: print('Неизвестная команда')
