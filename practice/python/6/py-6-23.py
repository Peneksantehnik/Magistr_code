n = int(input())
a = 100 + 3 * max(0, n - 50)
b = 6 * n
print(min(a, b), abs(a - b))
