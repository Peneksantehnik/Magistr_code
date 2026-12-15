a = int(input())
b = int(input())
x = int(input())
d = abs(x - a) - abs(x - b)
if d < 0:
    print('A')
elif d > 0:
    print('B')
else:
    print('AB')
