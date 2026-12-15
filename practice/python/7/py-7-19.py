y = int(input())
if y % 400 == 0:
    print('да')
elif y % 100 == 0:
    print('нет')
elif y % 4 == 0:
    print('да')
else:
    print('нет')
