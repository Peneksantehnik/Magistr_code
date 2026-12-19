def plan(start,end,duration,step):
    if not 0<=start<end<=1440 or duration<=0 or step<=0:
        print('Ошибка диапазона'); return
    slots=range(start,end-duration+1,step)
    print('Окна:',len(slots))
    for x in slots: print(x,x+duration)
    if len(slots): print('Последнее окончание:',slots[-1]+duration)
while True:
    cmd=input('plan/exit: ')
    if cmd=='exit': break
    if cmd=='plan':
        start=int(input()); end=int(input()); duration=int(input()); step=int(input())
        plan(start,end,duration,step)
    else: print('Неизвестная команда')
