b = [input() for i in range(3)]
lines = b + [''.join(col) for col in zip(*b)]
lines += [b[0][0] + b[1][1] + b[2][2], b[0][2] + b[1][1] + b[2][0]]
if 'XXX' in lines:
    print('X')
elif 'OOO' in lines:
    print('O')
elif '.' in ''.join(b):
    print('игра')
else:
    print('ничья')
