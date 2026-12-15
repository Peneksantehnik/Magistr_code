value = 0
op = input()
while op != 'стоп':
    n = int(input())
    if op == '/' and n == 0:
        print('ошибка')
    else:
        if op == '+':
            value += n
        elif op == '-':
            value -= n
        elif op == '*':
            value *= n
        elif op == '/':
            value /= n
        print(value)
    op = input()
print('Итог', value)
