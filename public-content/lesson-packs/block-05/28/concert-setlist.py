# Планировщик концертного сет-листа
def number(prompt, low, high):
    text = input(prompt)
    if text == '' or len(text)>6:
        return -1
    for char in text:
        if char not in '0123456789':
            return -1
    value = int(text)
    if low <= value <= high:
        return value
    return -1

def show(names, seconds, limit):
    total = 0
    if len(names) == 0:
        print('Сет-лист пуст')
    for i in range(len(names)):
        print(i+1, names[i], '| старт:', total, '| длительность:', seconds[i])
        total += seconds[i]
    print('Итого:', total, 'с')
    if total <= limit:
        print('Остаток:', limit-total, 'с')
    else:
        print('Превышение:', total-limit, 'с')

names = []
seconds = []
limit = 600
print('Планировщик сет-листа')
while True:
    print('1 Добавить | 2 Удалить | 3 Переместить | 4 Лимит | 5 Сет-лист | 6 Длительность | 0 Выход')
    cmd = input('Команда: ')
    if cmd == '0':
        print('Работа завершена')
        break
    elif cmd == '1':
        title = input('Название: ').strip()
        duration = number('Длительность: ',1,3600)
        if title == '' or duration == -1:
            print('Ошибка данных')
        else:
            names.append(title)
            seconds.append(duration)
            print('Добавлено')
    elif cmd == '2':
        pos = number('Номер: ',1,len(names))
        if pos == -1:
            print('Неверный номер')
        else:
            names.pop(pos-1)
            seconds.pop(pos-1)
            print('Удалено')
    elif cmd == '3':
        old = number('Старая позиция: ',1,len(names))
        new = number('Новая позиция: ',1,len(names))
        if old == -1 or new == -1:
            print('Неверный номер')
        else:
            names.insert(new-1,names.pop(old-1))
            seconds.insert(new-1,seconds.pop(old-1))
            print('Перемещено')
    elif cmd == '4':
        new_limit = number('Лимит: ',1,36000)
        if new_limit == -1:
            print('Ошибка данных')
        else:
            limit = new_limit
            print('Лимит:',limit)
    elif cmd == '5':
        show(names,seconds,limit)
    elif cmd == '6':
        pos = number('Номер: ',1,len(names))
        duration = number('Новая длительность: ',1,3600)
        if pos == -1 or duration == -1:
            print('Ошибка данных')
        else:
            seconds[pos-1] = duration
            print('Изменено')
    else:
        print('Неизвестная команда')
