a = int(input())
b = int(input())
c = int(input())
if (a == b or a == c or b == c) and (not a == b == c):
    print('да')
else:
    print('нет')
