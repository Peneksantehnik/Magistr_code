a = int(input())
b = int(input())
w = int(input())
h = int(input())
if a <= w and b <= h or (a <= h and b <= w):
    print('да')
else:
    print('нет')
