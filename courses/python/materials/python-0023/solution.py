def move(a, b, command):
    if command == 'a':
        a = 5
    elif command == 'b':
        b = 0
    elif command == 'c':
        amount = min(a, 3-b)
        a -= amount
        b += amount
    return [a, b]

assert move(2, 3, '?') == [2, 3]
big = small = 0
for cmd in ['a','c','b','c','a','c']:
    state = move(big, small, cmd)
    big = state[0]
    small = state[1]
if big == 4:
    print('Победа:', big, small)
else:
    print('Ещё не решено')
