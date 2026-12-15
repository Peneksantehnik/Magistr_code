def move(pos, delta):
    return min(10, max(0, pos + delta))
x = 5
for i in range(int(input())):
    x = move(x, int(input()))
    print(x)
