x = int(input())
y = int(input())
a = int(input())
b = int(input())
if x == a and y != b or (x != a and y == b):
    print('да')
else:
    print('нет')
