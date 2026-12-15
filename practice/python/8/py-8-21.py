a = int(input())
b = int(input())
c = int(input())
d = int(input())
if a < b and c < d and (min(b, d) - max(a, c) >= 15):
    print('да')
else:
    print('нет')
