def book(data):
    hour = input('Час: ')
    name = input('Команда: ').strip()
    try:
        slot = int(hour)
    except ValueError:
        print('Введи целое число, например 2.')
        return
    if not 9<=slot<=17 or not name or slot in data: print('Отказ')
    else: data[slot]=name; print('Бронь создана')
def cancel(data):
    try:
        slot = int(input('Час: '))
    except ValueError:
        print('Введи целое число, например 2.')
        return
    if slot in data: del data[slot]; print('Отменено')
    else: print('Нет брони')
def show(data):
    if not data: print('Свободно')
    for slot in sorted(data): print(slot,data[slot])
data={}
while True:
    cmd=input('book/cancel/show/exit: ')
    if cmd=='exit': break
    elif cmd=='book': book(data)
    elif cmd=='cancel': cancel(data)
    elif cmd=='show': show(data)
    else: print('Неизвестная команда')
