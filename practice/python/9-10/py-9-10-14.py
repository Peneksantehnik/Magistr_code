x = int(input())
y = int(input())
cmd = input()
if cmd == 'домой':
    print(0, 0)
elif cmd == 'зеркало':
    print(-x, -y)
elif cmd == 'прыжок':
    print(y, x)
else:
    print(x, y)
