def time(n, rate, start):
    return rate * n + start
n = int(input())
diff = time(n, 4, 10) - time(n, 6, 2)
if diff < 0:
    print(1, -diff)
elif diff > 0:
    print(2, diff)
else:
    print(0, 0)
