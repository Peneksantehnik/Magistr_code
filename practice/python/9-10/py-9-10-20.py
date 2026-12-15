a = input()
b = input()
opened = a == 'синий'
if b == 'синий':
    opened = not opened
elif b == 'красный':
    opened = False
if opened:
    print('открыто')
else:
    print('закрыто')
