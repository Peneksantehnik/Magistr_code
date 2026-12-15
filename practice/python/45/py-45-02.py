a = sorted(map(int, input().split()))
n = len(a)
print((a[(n - 1) // 2] + a[n // 2]) / 2)
