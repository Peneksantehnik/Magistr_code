# Планировщик задач с зависимостями
def number(prompt, low, high):
    text = input(prompt)
    if len(text)==0 or len(text)>2:
        return -1
    for char in text:
        if char not in '0123456789':
            return -1
    value = int(text)
    if low <= value <= high:
        return value
    return -1

def show(names, depends):
    if len(names)==0:
        print('Задач нет')
    for i in range(len(names)):
        print(i+1, names[i], '| после:',depends[i])

def make_plan(depends):
    result = []
    while len(result)<len(depends):
        chosen = 0
        for i in range(len(depends)):
            if i+1 not in result and (depends[i]==0 or depends[i] in result):
                chosen = i+1
                break
        if chosen==0:
            break
        result.append(chosen)
    return result

def show_plan(names,depends):
    plan = make_plan(depends)
    if len(names)==0:
        print('Задач нет')
    for pos in plan:
        print('Выполнить:',pos,names[pos-1])
    if len(plan)==len(names):
        print('План готов:',len(plan),'задач')
    else:
        print('Цикл зависимостей; заблокированы:')
        for i in range(len(names)):
            if i+1 not in plan:
                print(i+1,names[i])

names = []
depends = []
print('Планировщик задач')
while True:
    print('1 Добавить | 2 Изменить связь | 3 Перечень | 4 План | 0 Выход')
    cmd = input('Команда: ')
    if cmd=='0':
        print('Работа завершена')
        break
    elif cmd=='1':
        if len(names)==30:
            print('Достигнут лимит')
            continue
        name = input('Название: ').strip()
        dep = number('После задачи (0 — нет): ',0,len(names))
        if name=='' or name in names or dep==-1:
            print('Ошибка данных')
        else:
            names.append(name)
            depends.append(dep)
            print('Добавлено')
    elif cmd=='2':
        pos = number('Номер задачи: ',1,len(names))
        dep = number('Новый предшественник: ',0,len(names))
        if pos==-1 or dep==-1 or pos==dep:
            print('Ошибка данных')
        else:
            depends[pos-1] = dep
            print('Связь изменена')
    elif cmd=='3':
        show(names,depends)
    elif cmd=='4':
        show_plan(names,depends)
    else:
        print('Неизвестная команда')
