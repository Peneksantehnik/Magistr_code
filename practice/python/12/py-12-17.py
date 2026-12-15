n = int(input())
best = int(input())
day = 1
for i in range(2, n + 1):
    v = int(input())
    if v > best:
        day = i
        best = v
print(day, best)
