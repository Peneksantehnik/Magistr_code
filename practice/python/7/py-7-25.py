x = int(input())
y = int(input())
if x * x + y * y == 0:
    print('O')
elif x == 0:
    print('Y')
elif y == 0:
    print('X')
else:
    print('вне осей')
