b = int(input())
cmd = input()
while cmd != 'выход':
    n = int(input())
    if n > 0 and cmd == 'внести':
        b += n
        print(b)
    elif cmd == 'снять' and 0 < n <= b and (n % 100 == 0):
        b -= n
        print(b)
    else:
        print('отказ')
    cmd = input()
print('Итог', b)
