# Калькулятор общих расходов поездки
def number(prompt,low,high):
    text = input(prompt)
    if text=='' or len(text)>6:
        return -1
    for char in text:
        if char not in '0123456789':
            return -1
    value = int(text)
    if low<=value<=high:
        return value
    return -1

def add_expense(balance,payer,amount):
    result = balance[:]
    share = amount//len(result)
    rest = amount%len(result)
    for i in range(len(result)):
        result[i] -= share
        if i<rest:
            result[i] -= 1
    result[payer-1] += amount
    return result

def show_balances(names,balance,total):
    print('Расходы:',total,'руб.')
    for i in range(len(names)):
        print(i+1,names[i],'| баланс:',balance[i])

def settlement(names,balance):
    remaining = balance[:]
    count = 0
    while True:
        debtor = -1
        creditor = -1
        for i in range(len(remaining)):
            if debtor==-1 and remaining[i]<0:
                debtor=i
            if creditor==-1 and remaining[i]>0:
                creditor=i
        if debtor==-1 or creditor==-1:
            break
        transfer = min(-remaining[debtor],remaining[creditor])
        print(names[debtor],'->',names[creditor],':',transfer,'руб.')
        remaining[debtor] += transfer
        remaining[creditor] -= transfer
        count += 1
    if count==0:
        print('Переводы не нужны')
    else:
        print('Переводов:',count)

names = []
balance = []
total = 0
print('Общие расходы поездки')
while True:
    print('1 Участник | 2 Расход | 3 Балансы | 4 Переводы | 5 Новая поездка | 0 Выход')
    cmd = input('Команда: ')
    if cmd=='0':
        print('Работа завершена')
        break
    elif cmd=='1':
        if total>0 or len(names)==12:
            print('Нельзя добавить участника')
            continue
        name = input('Псевдоним: ').strip()
        if name=='' or name in names:
            print('Ошибка данных')
        else:
            names.append(name)
            balance.append(0)
            print('Участник добавлен')
    elif cmd=='2':
        if len(names)<2:
            print('Нужны минимум два участника')
            continue
        payer = number('Номер плательщика: ',1,len(names))
        amount = number('Сумма в рублях: ',1,100000)
        if payer==-1 or amount==-1:
            print('Ошибка данных')
        else:
            balance=add_expense(balance,payer,amount)
            total += amount
            print('Расход учтён')
    elif cmd=='3':
        show_balances(names,balance,total)
    elif cmd=='4':
        settlement(names,balance)
    elif cmd=='5':
        names=[]
        balance=[]
        total=0
        print('Новая поездка')
    else:
        print('Неизвестная команда')
