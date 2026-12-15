parts = input().split()
if parts and parts[0] == '/echo':
    print(' '.join(parts[1:]) or 'Нужен текст')
else:
    print('Нет команды')
