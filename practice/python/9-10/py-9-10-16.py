path = input()
act = input()
e = 10
if path == 'лифт':
    e = e - 7
else:
    e = e - 4
if act == 'зажечь' and e >= 5:
    print('сигнал', e - 5)
else:
    print('тишина', e)
