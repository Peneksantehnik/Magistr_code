name = 'не знаю'
waiting = False
while True:
    s = input()
    if s == 'стоп':
        break
    if waiting:
        name = s
        waiting = False
    elif s == 'имя':
        waiting = True
    elif s == 'кто':
        print(name)
