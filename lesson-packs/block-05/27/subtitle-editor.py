# Редактор субтитров для ролика
def time_seconds(mark):
    if len(mark) != 5 or mark[2] != ':':
        return -1
    for char in mark[:2] + mark[3:]:
        if char not in '0123456789':
            return -1
    seconds = int(mark[3:])
    if seconds >= 60:
        return -1
    return int(mark[:2])*60 + seconds

script = ''
last_time = -1
count = 0
length = 0
print('Редактор субтитров')
while True:
    print('1 Добавить | 2 Просмотр | 3 Статистика | 4 Очистить | 0 Выход')
    command = input('Команда: ')
    if command == '0':
        print('Работа завершена')
        break
    elif command == '1':
        row = input('MM:SS|текст: ')
        pos = row.find('|')
        if pos == -1 or row.count('|') != 1:
            print('Ошибка формата')
            continue
        mark = row[:pos]
        text = row[pos+1:].strip()
        seconds = time_seconds(mark)
        if seconds == -1 or text == '':
            print('Ошибка формата')
        elif seconds <= last_time:
            print('Время должно возрастать')
        else:
            script += mark + ' — ' + text + '\n'
            last_time = seconds
            count += 1
            length += len(text)
            print('Добавлено')
    elif command == '2':
        if count == 0:
            print('Сценарий пуст')
        else:
            print(script, end='')
    elif command == '3':
        print('Фраз:', count, '| Символов:', length)
    elif command == '4':
        script = ''
        last_time = -1
        count = 0
        length = 0
        print('Очищено')
    else:
        print('Неизвестная команда')
