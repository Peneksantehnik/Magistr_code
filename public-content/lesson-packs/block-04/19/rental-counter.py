stock = 6
revenue = 0

while True:
    command = input('1 взять / 2 вернуть / 3 отчёт / 4 выход: ')
    if command == '4':
        print('Итог', stock, revenue)
        break
    elif command == '3':
        print('Остаток', stock, 'Выдано', 6 - stock, 'Выручка', revenue)
    elif command == '1' or command == '2':
        try:
            n = int(input('Количество: '))
        except ValueError:
            print('Введи целое число, например 2.')
            continue

        if command == '1' and 0 < n <= stock:
            stock -= n
            revenue += 120 * n
        elif command == '2' and 0 < n <= 6 - stock:
            stock += n
        else:
            print('Операция отклонена')
    else:
        print('Неизвестная команда')
