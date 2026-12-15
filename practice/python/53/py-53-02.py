history = []
for i in range(int(input())):
    line = input().strip()
    if line == '/clear':
        history.clear()
    elif line:
        history.append(line)
print('\n'.join(history[-3:]) or 'пусто')
