def blank():
    a=[]
    for i in range(4): a.append([0,0,0,0])
    return a
def show(a):
    for row in a:
        line=''
        for x in row:
            if x: line+='#'
            else: line+='.'
        print(line)
a=blank()
while True:
    cmd=input('paint/show/count/clear/exit: ')
    if cmd=='exit': break
    elif cmd=='show': show(a)
    elif cmd=='clear': a=blank()
    elif cmd=='count':
        total=0
        for row in a: total+=sum(row)
        print('Клеток:',total)
    elif cmd=='paint':
        row = input('Строка (0–3): ')
        column = input('Столбец (0–3): ')
        value = input('Цвет (0 или 1): ')
        try:
            r, c, v = int(row), int(column), int(value)
        except ValueError:
            print('Введи целое число, например 2.')
            continue
        if 0<=r<4 and 0<=c<4 and v in [0,1]: a[r][c]=v
        else: print('Ошибка')
    else: print('Неизвестная команда')
