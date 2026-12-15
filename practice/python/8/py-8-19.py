x = int(input())
y = int(input())
if x * x + y * y <= 100 and abs(x) > 1 and (abs(y) > 1):
    print('да')
else:
    print('нет')
